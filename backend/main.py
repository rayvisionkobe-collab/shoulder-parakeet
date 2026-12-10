# Shoulder Parakeet - Cloud Run プロキシ
# PagesのJSから直接LLMを呼ばない。ここで匿名化、辞書抜粋、出力チェックをする
import os, re, json, time
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.after_request
def add_cors(resp):
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    resp.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return resp

# --- 不正アクセス検知ログ ---
# Cloud Run のリクエストログには全アクセスが残るが埋もれるため、怪しい
# リクエストだけを構造化ログ (severity=WARNING の JSON 1行) で印を付ける。
# 正常なリクエストには何も出さない。レスポンスには一切触れない (観測のみ)。
PROBE_PREFIXES = ('/.env', '/.git', '/wp-admin', '/wp-login.php',
                  '/phpmyadmin', '/.aws', '/config', '/actuator')
PROBE_EXTENSIONS = ('.php', '.asp', '.aspx', '.jsp')

def classify_security_event(path, status):
    """検知対象なら reason を、対象外なら None を返す (純粋関数・テスト用)。"""
    p = (path or '').lower()
    if p.startswith(PROBE_PREFIXES) or p.endswith(PROBE_EXTENSIONS):
        return 'probe_path'
    if status == 404:
        return 'not_found'
    if status in (400, 422):
        return 'bad_request'
    return None

@app.after_request
def security_log(resp):
    try:
        reason = classify_security_event(request.path, resp.status_code)
        if reason:
            forwarded = request.headers.get('X-Forwarded-For', '')
            client_ip = forwarded.split(',')[0].strip() if forwarded else (request.remote_addr or '')
            event = {
                'severity': 'WARNING',
                'security_event': True,
                'reason': reason,
                'method': request.method,
                'path': request.path,
                'status': resp.status_code,
                'client_ip': client_ip,
                'user_agent': request.headers.get('User-Agent', ''),
            }
            print(json.dumps(event, ensure_ascii=False), flush=True)
    except Exception:
        pass
    return resp

@app.route('/api/chat', methods=['OPTIONS'])
def chat_options():
    return ('', 204)
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3.6-flash')

# 伏せ字化: 氏名、電話、住所、口座、暗証番号など
PATTERNS = [
    (r'0\d{1,4}[-\s]\d{1,4}[-\s]\d{3,4}', '[電話番号]'),
    (r'\d{4}[-\s]\d{4}[-\s]\d{4}[-\s]\d{4}', '[カード番号]'),
    (r'[\w.-]+@[\w.-]+', '[メール]'),
    (r'暗証番号\s*[はが:：]?\s*\d+', '暗証番号 [伏せ字]'),
    (r'あんしょうばんごう', '暗証番号'),
]

def anonymize(text: str) -> str:
    out = text
    for pat, rep in PATTERNS:
        out = re.sub(pat, rep, out)
    return out

def load_template():
    with open('prompt_templates/base.txt', encoding='utf-8') as f:
        return f.read()

def safety_check(reply: str, mode: str) -> str:
    # 最低限の出力チェック: 脅迫予告が入っていたら落とす
    if '警察に連絡する' in reply or '警察を呼ぶ' in reply:
        reply = reply.replace('警察に連絡する', '席を離れてから相談する').replace('警察を呼ぶ', '席を離れてから相談する')
    return reply

# --- Patch 6: ベイズ＋RAG ゲート (§15 の4層構造 / §16.3 の機構) ---
# 辞書で返せるものは Gemini を呼ばない。辞書が無い・読めない場合は
# ゲート無効 (従来どおり Gemini 経路) で fail-safe にする。
import math, unicodedata
from collections import Counter

def normalize_text(s: str) -> str:
    s = unicodedata.normalize('NFKC', str(s or '')).lower()
    return re.sub(r'[\s。、！？!?・「」『』（）()\[\]【】…ー~〜]', '', s)

def _features(s: str):
    t = normalize_text(s)
    return [t[i:i + 2] for i in range(len(t) - 1)]

class BayesGate:
    """辞書エントリをクラスとする素朴ベイズ (§16.4: prior + likelihood、+1 スムージング)。"""
    def __init__(self, entries):
        self.entries = entries
        self.exact = {}
        self.class_counts = Counter()
        self.feat_counts = {}
        self.total_feats = Counter()
        self.vocab = set()
        total_examples = 0
        for e in entries:
            exs = e.get('examples', [])
            self.class_counts[e['id']] = len(exs)
            total_examples += len(exs)
            fc = Counter()
            for ex in exs:
                for f in _features(ex):
                    fc[f] += 1
                    self.vocab.add(f)
                for kw in e.get('keywords', []):
                    k = 'KW:' + normalize_text(kw)
                    fc[k] += 2
                    self.vocab.add(k)
                self.exact[(e['mode'], normalize_text(ex))] = e
            self.feat_counts[e['id']] = fc
            self.total_feats[e['id']] = sum(fc.values())
        self.total_examples = max(total_examples, 1)
        self.V = max(len(self.vocab), 1)

    def classify(self, text):
        t = normalize_text(text)
        feats = _features(text)
        for e in self.entries:
            for kw in e.get('keywords', []):
                k = normalize_text(kw)
                if k and k in t:
                    feats.append('KW:' + k)
        scores = {}
        for e in self.entries:
            eid = e['id']
            prior = self.class_counts[eid] / self.total_examples
            logp = math.log(prior) if prior > 0 else -1e9
            denom = self.total_feats[eid] + self.V
            fc = self.feat_counts[eid]
            for f in feats:
                logp += math.log((fc.get(f, 0) + 1) / denom)
            scores[eid] = logp
        if not scores:
            return []
        m = max(scores.values())
        exps = {k: math.exp(v - m) for k, v in scores.items()}
        z = sum(exps.values()) or 1.0
        by_id = {e['id']: e for e in self.entries}
        return sorted(((by_id[k], exps[k] / z) for k in exps), key=lambda x: -x[1])

def _load_gate():
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dictionary.json')
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        entries = data.get('entries', [])
        if entries:
            print(f'[INFO] dictionary loaded: {len(entries)} entries')
            return BayesGate(entries)
    except Exception as e:
        print(f'[WARN] dictionary load failed: {e}')
    return None

GATE = _load_gate()

def build_excerpt(mode):
    """RAG 用の辞書抜粋。mode 指定時はそのモードの例だけ、None のときは広め (各モード最大1件)。"""
    if GATE is None:
        return 'なし'
    picked = []
    if mode:
        picked = [e for e in GATE.entries if e['mode'] == mode][:3]
    else:
        seen = set()
        for e in GATE.entries:
            if e['mode'] not in seen:
                picked.append(e)
                seen.add(e['mode'])
    if not picked:
        return 'なし'
    lines = []
    for e in picked:
        lines.append('例: ' + ' / '.join(e.get('examples', [])[:2]))
        lines.append('返しの型: 発話案「' + e.get('utterance', '') + '」 ほどき: ' + e.get('note', ''))
    return '\n'.join(lines)

def dict_reply_response(entry, started, source, confidence):
    # 表示は 発話案 を先に、ほどき (解説) を下に小さく (frontend が utterance/note で振り分ける)
    utterance = safety_check(entry.get('utterance', ''), entry['mode'])
    note = safety_check(entry.get('note', ''), entry['mode'])
    reply = utterance + ('\n' + note if note else '')
    latency = int((time.time() - started) * 1000)
    print(f'[INFO] {time.strftime("%Y-%m-%dT%H:%M:%S")} ai_used=false source={source} entry={entry["id"]} conf={confidence:.3f} latency_ms={latency}')
    return jsonify({'reply': reply, 'utterance': utterance, 'note': note, 'latency_ms': latency, 'fallback': False, 'ai_used': False, 'source': source})

@app.route('/health')
def health():
    return jsonify({'ok': True, 'time': time.strftime('%Y-%m-%dT%H:%M:%S%z')})

@app.route('/api/chat', methods=['POST'])
def chat():
    body = request.get_json(force=True, silent=True) or {}
    mode = body.get('mode', 'couple')
    text = body.get('text', '')
    history = body.get('history', [])[:3]
    started = time.time()
    anon_text = anonymize(text)
    anon_history = [anonymize(str(h)) for h in history]

    # Patch 6 ゲート: 完全一致 → ベイズ確信度 の順に辞書を当てる (§16.3)。
    # 辞書で返せたら Gemini は呼ばない。外れたら RAG 抜粋を付けて Gemini へ。
    dict_excerpt = 'なし'
    if GATE is not None:
        hit = GATE.exact.get((mode, normalize_text(anon_text)))
        if hit:
            return dict_reply_response(hit, started, 'dict_exact', 1.0)
        rag_mode = mode
        ranked = GATE.classify(anon_text)
        if ranked:
            top_entry, top_p = ranked[0]
            second_p = ranked[1][1] if len(ranked) > 1 else 0.0
            if top_entry['mode'] == mode and top_p >= 0.85:
                return dict_reply_response(top_entry, started, 'dict_bayes', top_p)
            # 確信度 0.5 以上かつ僅差でなければ上位モードの例だけに絞る。
            # それ以外 (0.5 未満 / 差 0.1 以下) は断定せず広めに渡す。
            rag_mode = top_entry['mode'] if (top_p >= 0.5 and (top_p - second_p) > 0.1) else None
        dict_excerpt = build_excerpt(rag_mode)

    # GEMINI_API_KEY がないときは定型で返す (2秒フォールバックの考え方)
    if not GEMINI_API_KEY:
        reply = 'その気持ち、受け取りました。少しだけ柔らかく言い直すと、こう伝わります。\n「' + anon_text + '」の気持ちを大事にしたいと思っています。'
        return jsonify({'reply': safety_check(reply, mode), 'latency_ms': int((time.time()-started)*1000), 'fallback': True})

    prompt = load_template().format(mode=mode, text=anon_text, dict_excerpt=dict_excerpt, history=anon_history)
    payload = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {
            'maxOutputTokens': 1024,
            'thinkingConfig': {'thinkingLevel': 'low'},
        },
    }
    # Patch 4: クォータはモデルごとに別枠。429/503/404 では待たずに次のモデルへ
    # 進む。待つのは同じモデルにもう1回かけるときだけ (fetch.py v74 の設計を移植
    # したが、別モデルへの逃げでの待ちは不要と判明)
    models = []
    # Patch 5: 2026-12-01 の実績ログ (gemini ok model=gemini-3.5-flash-lite) に
    # 基づき、通ったモデルをチェーンの先頭に置く (§16.9 の1番)
    for m in ['gemini-3.5-flash-lite', GEMINI_MODEL, 'gemini-3.8-flash',
              'gemini-3.6-flash', 'gemini-3.1-flash-lite', 'gemini-3-flash-preview']:
        if m and m not in models:
            models.append(m)
    reply = None
    used_model = None
    for model in models:
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}'
        try:
            r = requests.post(url, json=payload, timeout=60)
        except Exception as e:
            print(f'[ERROR] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini failed model={model}: {type(e).__name__}')
            continue
        if r.status_code == 200:
            try:
                reply = r.json()['candidates'][0]['content']['parts'][0]['text']
                used_model = model
            except Exception as e:
                print(f'[ERROR] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini parse failed model={model}: {type(e).__name__}')
                continue
            break
        print(f'[ERROR] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini http {r.status_code} model={model} body_len={len(r.text)}')
        # 別モデルへ逃げるときは待たない（クォータはモデル別）。同じモデルの
        # 再試行のときだけ待つ。
    if used_model:
        print(f'[INFO] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini ok model={used_model}')
    if reply is None:
        reply = '今はうまく繋がりませんでした。少し間を置いて、もう一度試してください。'
        return jsonify({'reply': reply, 'latency_ms': int((time.time()-started)*1000), 'fallback': True, 'ai_used': True, 'source': 'gemini_failed'})

    reply = safety_check(reply, mode)
    latency = int((time.time() - started) * 1000)
    print(f'[INFO] {time.strftime("%Y-%m-%dT%H:%M:%S")} ai_used=true source=gemini model={used_model} latency_ms={latency}')
    return jsonify({'reply': reply, 'latency_ms': latency, 'fallback': False, 'ai_used': True, 'source': 'gemini'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '8080')))
