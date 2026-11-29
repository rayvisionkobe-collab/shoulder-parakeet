[spec-cloud-ai.md](https://github.com/user-attachments/files/35583631/spec-cloud-ai.md)
# クラウドAI仕様 - 概要

Pages -> Workers -> Cloud Run -> LLM

- 生音声は送らない
- 伏せ字化は端末とバックエンドの2重で
- ストリーミングで返し、2秒超えたら定型に切り替える
- ログは匿名化済みのみ
