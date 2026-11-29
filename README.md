# 肩の上のインコ / Shoulder Parakeet

聞いて、ほぐして、話す。聴く話す支援アプリ。

- 日本語タイトル: 肩の上のインコ
- 英語タイトル: Shoulder Parakeet / A Parakeet on Your Shoulder
- 公開 v1: 夫婦 / 親子げんか / 職場 / 接客 / カスハラ / 怪しい勧誘、詐欺
- v2へ延期: 片思い / 子ども / 障害特性

詳細は `Shoulder Parakeet Plan.md` を参照。

## 構成

- `frontend/` : GitHub Pages で配る静的フロント。APIキーは置かない
- `backend/` : Cloud Run で動くプロキシ。前処理、匿名化、プロンプト組み立て、出力チェック
- `docs/` : 仕様
- `.github/workflows/` : Pagesデプロイと辞書更新

## GitHubでやること (初回のみ)

1. GitHubでリポジトリを作る。名前は `shoulder-parakeet`
   - Public にする。フロントだけなら Public でよい
   - 辞書の詳細や設計の生データを分けたい場合は、別途 Private リポジトリを用意する
2. このフォルダの中身を全部 push する
   ```bash
   cd shoulder-parakeet
   git init
   git add .
   git commit -m "init: shoulder parakeet scaffold"
   git branch -M main
   git remote add origin https://github.com/<自分のアカウント>/shoulder-parakeet.git
   git push -u origin main
   ```
3. Settings > Pages で Source を GitHub Actions にする
4. Settings > Secrets and variables > Actions で次を登録する
   - `GEMINI_API_KEY` : LLM用。フロントには置かない
5. `frontend/` が Pages で配信されることを確認する
   - URL例: `https://<自分のアカウント>.github.io/shoulder-parakeet/`

## ローカルで動かす

フロントだけ:
```bash
cd frontend
python3 -m http.server 8000
# http://localhost:8000 を開く
```

バックエンドだけ:
```bash
cd backend
pip install -r requirements.txt
export GEMINI_API_KEY=xxx
python main.py
# http://localhost:8080/health を確認
```

## ルール

- APIキーはフロントに置かない
- 写真や個人情報を GitHub に置かない
- 侮辱語は復唱しない。存在しない事実を補わない
- 1ターンに最適解を1つだけ出す
