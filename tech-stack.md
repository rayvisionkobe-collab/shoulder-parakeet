# tech-stack（技術記録）

中央台帳：ミラ管理「技術台帳」と同期する、このリポジトリの技術記録。

## 使っている技術
- Python / Flask バックエンド（backend/main.py）、gunicorn
- Google Cloud Run ＋ Docker（backend/Dockerfile）、Cloud Build による自動デプロイ
- Gemini API 統合：モデルフォールバックチェーン（taiyou-kyodatsu から移植、2026-12-02）
- ルールベース安全判定（backend/safety_rules.json）、プロンプトテンプレート分離（backend/prompt_templates/）
- 静的フロント：HTML/CSS/JS、GitHub Pages、辞書JSONの遅延読み込み

## 再利用メモ
- 安全判定を LLM に任せずルールで持つ設計は、福祉・支援系ツールの安全層として横展開できる。

## 自動記録
（新しい技術の使用や構成変更を検出したら、ここに日付付きで追記する）
