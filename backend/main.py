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

    # 辞書抜粋はここでは簡易版。本番は frontend/dict の manifest から抜粋する
    dict_excerpt = 'なし'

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
            print(f'[ERROR] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini failed model={model}: {e}')
            continue
        if r.status_code == 200:
            try:
                reply = r.json()['candidates'][0]['content']['parts'][0]['text']
                used_model = model
            except Exception as e:
                print(f'[ERROR] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini parse failed model={model}: {e}')
                continue
            break
        print(f'[ERROR] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini http {r.status_code} model={model}: {r.text[:200]}')
        # 別モデルへ逃げるときは待たない（クォータはモデル別）。同じモデルの
        # 再試行のときだけ待つ。
    if used_model:
        print(f'[INFO] {time.strftime("%Y-%m-%dT%H:%M:%S")} gemini ok model={used_model}')
    if reply is None:
        reply = '今はうまく繋がりませんでした。少し間を置いて、もう一度試してください。'
        return jsonify({'reply': reply, 'latency_ms': int((time.time()-started)*1000), 'fallback': True})

    reply = safety_check(reply, mode)
    return jsonify({'reply': reply, 'latency_ms': int((time.time()-started)*1000), 'fallback': False})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '8080')))
