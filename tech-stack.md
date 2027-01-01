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
- 2027-01-01（2026-12月次見直し）: 新規＝Dependabot設定（pip/docker/github-actions、週次、2026-12-09）、CodeQLワークフロー（codeql.yml、同日）、セキュリティイベントログ（不審リクエスト記録、同日）、Geminiエラーログの機微情報除去（CodeQL High対応、2026-12-10）。依存更新＝Flask 3.0.0→3.1.3、requests 2.32.0→2.33.0。判定方式＝ベイズ＋RAGゲート＋種辞書（Patch 5–6、2026-12-04。gemini-3.5-flash-liteをチェーン先頭へ）。辞書は15件→18件（職場3件・夫婦3件・fraud_voice_clone追加。データ拡充であり技術構成の変更ではない）。update-dict.yml の更新あり。
