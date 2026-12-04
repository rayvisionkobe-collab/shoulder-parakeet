// 肩の上のインコ - フロント (APIキーは持たない。バックエンドだけを呼ぶ)
const MODES = {
  couple: '夫婦',
  parent: '親子げんか',
  work: '職場',
  service: '接客',
  harassment: 'カスハラ',
  fraud: '怪しい勧誘、詐欺',
};
let currentMode = 'couple';
let timer = null;
let devLogs = [];

// モード切替
document.querySelectorAll('#modeNav button').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#modeNav button').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentMode = btn.dataset.mode;
    document.getElementById('modeLabel').textContent = 'モード: ' + MODES[currentMode];
  });
});

// 1文字ずつフェードイン、句読点で一呼吸
function typewriter(text, el, done) {
  el.textContent = '';
  let i = 0;
  clearInterval(timer);
  timer = setInterval(() => {
    if (i >= text.length) {
      clearInterval(timer);
      if (done) done();
      return;
    }
    el.textContent += text[i];
    const ch = text[i];
    i++;
    if (ch === '。' || ch === '、' || ch === '！' || ch === '？') {
      clearInterval(timer);
      setTimeout(() => typewriterRest(text, el, i, done), 220);
    }
  }, 28);
  function typewriterRest(full, element, start, cb) {
    let j = start;
    timer = setInterval(() => {
      if (j >= full.length) { clearInterval(timer); if (cb) cb(); return; }
      element.textContent += full[j];
      const c = full[j]; j++;
      if (c === '。' || c === '、') {
        clearInterval(timer);
        setTimeout(() => typewriterRest(full, element, j, cb), 220);
      }
    }, 28);
  }
}

function addLog(role, text) {
  const log = document.getElementById('log');
  const div = document.createElement('div');
  div.className = 'item';
  const now = new Date().toLocaleString('ja-JP');
  div.innerHTML = '<b>' + now + ' / ' + role + ' / ' + MODES[currentMode] + '</b>' + text.replace(/</g,'&lt;');
  log.prepend(div);
}

function addDevLog(msg) {
  const now = new Date().toISOString();
  devLogs.push(now + ' ' + msg);
  document.getElementById('devLog').textContent = devLogs.join('\n');
}

// バックエンド呼び出し。BACKEND_URL を設定すれば Cloud Run に繋がる
// 未設定のときは、ローカルの簡易フォールバックで返す (本番では使わない)
const BACKEND_URL = 'https://shoulder-parakeet-335328551935.asia-northeast1.run.app/api/chat'; // 例: https://shoulder-parakeet-xxx.run.app/api/chat

async function callBackend(text) {
  if (!BACKEND_URL) {
    // フォールバック: 定型の簡易言い換え
    return { reply: 'その気持ち、受け取りました。少しだけ柔らかく言い直すと、こう伝わります。\n「' + text + '」の気持ちを大事にしたいと思っています。' };
  }
  const res = await fetch(BACKEND_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode: currentMode, text, history: [] }),
  });
  if (!res.ok) throw new Error('backend error ' + res.status);
  const data = await res.json();
  return data;
}

document.getElementById('sendBtn').addEventListener('click', async () => {
  const input = document.getElementById('inputText');
  const text = input.value.trim();
  if (!text) return;
  addLog('あなた', text);
  const out = document.getElementById('output');
  out.textContent = 'インコが考えています…';
  try {
    const data = await callBackend(text);
    const finish = (logText) => {
      document.getElementById('outputMeta').textContent = '表示完了 - 自動で次へ進めます。「次へ」でスキップできます';
      addLog('インコ', logText);
      // 自動で次へ: 入力をクリアして待つ
      setTimeout(() => { input.value = ''; input.focus(); }, 800);
    };
    if (data.utterance) {
      // 辞書の返し: 発話案を先に大きく、ほどき (解説) は「対話の解説」ボックスに分けて表示する
      out.textContent = '';
      const u = document.createElement('div');
      u.className = 'utterance';
      const box = document.createElement('div');
      box.className = 'explain-box';
      const head = document.createElement('div');
      head.className = 'explain-head';
      head.textContent = '対話の解説';
      const n = document.createElement('div');
      n.className = 'note';
      box.appendChild(head);
      box.appendChild(n);
      box.style.display = 'none';
      out.appendChild(u);
      out.appendChild(box);
      typewriter(data.utterance, u, () => {
        n.textContent = data.note || '';
        box.style.display = '';
        finish(data.utterance + (data.note ? '\n' + data.note : ''));
      });
    } else {
      typewriter(data.reply, out, () => finish(data.reply));
    }
  } catch (e) {
    addDevLog('ERROR backend: ' + e.message);
    out.textContent = '今はうまく繋がりませんでした。少し間を置いて、もう一度試してください。';
  }
});

document.getElementById('nextBtn').addEventListener('click', () => {
  const input = document.getElementById('inputText');
  input.value = '';
  input.focus();
  document.getElementById('outputMeta').textContent = 'スキップしました';
});
