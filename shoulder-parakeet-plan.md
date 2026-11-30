# 肩の上のインコ / Shoulder Parakeet 開発計画と公開までの全工程と進捗

- 作成日: 2026-11-29
- 最終更新: 2026-12-01
- 状態: GitHub作成済み、Pages公開確認済み、Cloud Run ビルド失敗で停止中、未公開
- 次回開始地点: IAM で Cloud Build サービスアカウントに Developer Connect の権限を付ける続きから
- 対象: ユーザーアプリ側の開発と公開まで

## 1. アプリの目的と思想

### 1.1 目的
「肩の上のインコ」は、聞いて、ほぐして、話すを一つの動きにする聴く話す支援アプリである。

- インコは決めない。ユーザーの弱いところを支える
- 聞く、ほぐす、話すを分断しない
- 星新一『肩の上の秘書』を発想の起点とする
- 怒りや不安で言葉が荒れたとき、相手に伝わる形に整えて返す

### 1.2 基本原則
- 1ターンに最適解を1つだけ出す。選択肢を並べない
- 「何もしなければ」「こうすれば」といった条件分岐の言い回しを出さない
- バーは表示しない
- 余計なコピー、聴くボタンを増やさない
- フェードインは1文字ずつ、句読点で一呼吸置く
- 表示が終わったら自動で次へ進む。「次へ」もスキップとして使える
- 侮辱語は復唱しない
- 存在しない事実を補わない
- 決断は話し手のもの。アプリが奪わない
- 脅迫する相手に「警察に連絡する」と伝えない

### 1.3 開発の基礎ルール
- タイムスタンプは基本。ログ、進捗、失敗記録には日時を残す
- 設計と実装の乖離が出たら、意図と出力のずれを分析してから直す
- 過去の入力や返答を混ぜない。今回の入力だけで判断する
- 失敗は開発者管理画面に残す。ユーザー側に「訂正」表示は出さない

## 2. スコープ

### 2.1 公開 v1: 6モード
- 夫婦
- 親子げんか
- 職場
- 接客
- カスハラ
- 怪しい勧誘、詐欺

### 2.2 v2へ延期: 3モード
- 片思い
- 子ども
- 障害特性

### 2.3 v1での統合判断
- ホワイトハラスメントは職場に統合する。単独モードにしない
- 障害特性は v2で、本人視点の一人称発話として扱う。説明文にしない

## 3. モード別仕様

### 3.1 夫婦
- 「もう限界、実家に帰る」は、話し手の決断。アプリが引き取らない
- 「家事、手伝おうか」は責めではない。責めとして返さない
- モラハラ発話は復唱しない。意図だけを抽出して言い換える
- 比較や容姿への言及は、相手を傷つけない形にほぐす

### 3.2 親子げんか
- 親子それぞれの立場を固定しない。入力の話し手に寄り添う
- 感情の抽出、意図の抽出、言い換えの3段階を守る
- 「ひとてま確認」の考え方を、個人商店の接客とは別に、親子の文脈でも使う

### 3.3 職場
- 上司、同僚、部下の立場を入力から読み取る
- ホワイトハラスメントの例は、部下、後輩側の視点で扱う
- 白黒をつけず、関係が続く言い方に整える

### 3.4 接客
- 魚バーガーの魚抜き、ハンバーガーへの差し替え事例を基準ケースとする
- 実現可能性、価格、時間、アレルギー、品質保証を考える
- 個人店は厨房確認、チェーンはマニュアルとレジ操作の制約を考える
- 店都合に聞こえる言い方にしない。お客の体験から言葉を作る
- 品質保証や残り個数など、店側の思考と、お客への言い方を分ける

### 3.5 カスハラ
- 侮辱は復唱しない
- 土下座は受け入れない
- レベル1、2、3の3段階で返す
- レベル3は、対話を終えて席を離れることだけを言う
- 脅迫する相手に警察連絡を予告しない。席を離れてから、上司や警察へ緊急連絡する
- 録音の有無で暴言が正当化されることはない

### 3.6 怪しい勧誘、詐欺
- 電話か訪問かは入力から区別する。入力にない事実を作らない
- 銀行、ウイルス、暗番号の事例は、新パターン A-prime として扱う
- 「あんしょうばんごう」は、ユーザーのIME変換ミス。「暗証番号」の原文と意図を残す
- 連絡先は SOS47、#9110、188 を案内する
- 詐欺と断定できないときは、断定せず、確認と切り上げの言い方に整える

### 3.7 v2: 片思い、子ども、障害特性
- 片思いは、相手への伝え方と、自分の気持ちの整理を分ける
- 子どもは、年齢や発達に応じた言い方に整える。叱責を言い換えにしない
- 障害特性は、本人の一人称発話を中心にする
- アスペルガー例、認知症高齢者例は、「相手の言葉」スロットに入れる。説明文にしない

## 4. ユーザー体験仕様

### 4.1 画面構成
- スマホ、タブレット、PCのチャットを前提とする
- 入力は1か所に統一する
- モード表示は上部に分かりやすく出す
- カードは、事実、分析、条件と、仮説、助言に整理する
- 薄い文字や不要な音声ボタンを出さない
- モードラベルは、専門用語ではなく、誰でも分かる言葉にする

### 4.2 表示と音声
- リアルタイム音声入出力を前提とする
- 入出力プログラムは、端末内蔵ソフトとの接続を想定する
- フェードインは1文字ずつ、句読点で止まる
- 表示終了後に自動で進む。「次へ」でスキップもできる
- 音声は、ゆっくり、脅迫的に聞こえない速さで返す
- 音声が聞き取れなかった場合の、聞き返し文も用意する

### 4.3 会話ログ
- 会話ログは残す
- ユーザー向けの「訂正」表示は出さない
- 失敗ログは開発者管理画面に集約する

## 5. アーキテクチャ

### 5.1 全体像
```
[ユーザー端末: Pages 静的フロント]
  ↓ HTTPS
[Cloudflare Workers: 入口、レート制限、CORS]
  ↓
[Cloud Run: 前処理、匿名化、プロンプト組み立て]
  ↓
[LLM API: Gemini など]
  ↓
[Cloud Run: 出力チェック]
  ↓
[端末: 伏せ字戻し、表示、音声合成]
```

### 5.2 役割分担
- AIを使う部分と、使わない部分を分ける
- AI: 意図抽出、言い換え、ニュアンス調整
- AIを使わない部分: 安全判定、詐欺パターンの検出、辞書の適用、レベル判定、定型文の返却
- 安全判定はルールが担当する。LLMのブレに任せない

### 5.3 辞書、参照DB
- モード別に辞書、参照DBを持つ
- 辞書は Pages から配信する静的JSON
- アプリは起動時に manifest だけ読み、必要なモードの辞書だけ遅延読み込みする
- 辞書の定期更新は GitHub Actions で行う
- 辞書全部を1回のLLM呼び出しに送らない。キーワードに当たった抜粋だけ送る

### 5.4 太陽の涙との違い
- 太陽の涙: GitHub Actions で fetch.py が数回だけ Gemini API を呼び、Pagesは完成品を配るだけ。ブラウザからAPIは呼ばない
- 肩の上のインコ: ユーザー発言ごとに呼ぶ。PagesのJSから直接呼ばず、バックエンド経由で呼ぶ
- 共通点: APIキーはフロントに置かない。GitHub Secretsやバックエンド側に置く

### 5.5 APIキーの扱い
- APIキーはフロントのJSに埋め込まない
- 太陽の涙では、ActionsのSecretsに置き、アプリごとにキーを分けた
- 肩の上のインコでは、Cloud Run や Workers のシークレット管理に置く
- フロントはバックエンドだけを呼ぶ

### 5.6 クラウドAI利用の仕組み
- Pages → Workers → Cloud Run → LLM の順で呼ぶ
- 生音声はLLMに送らない。送るのはテキスト、韻律特徴、モード候補、安全フラグ、直前3ターン分の匿名化済み履歴、辞書抜粋だけ
- 氏名、電話番号、住所、口座情報、暗証番号は、端末側で先に伏せ字化する。バックエンドでも再チェックする
- LLMはストリーミングで返す。最初の句が来たら音声合成を開始する
- 遅延予算: 音声認識 200ms前後、LLM初回トークン 300ms前後、音声合成開始 200ms前後
- 2秒を超えたら、クラウドの続きを待たず、定型の簡易言い換えに切り替える
- 1ターンあたりの入力 2000トークン前後、出力 500トークン前後に抑える
- レート制限は IPや端末トークンごとに、1分間上限で絞る
- ログは匿名化済みのプロンプトと応答、遅延、トークン数、タイムスタンプだけ残す

## 6. クラウドの無料枠と選定

### 6.1 Cloudflare Workers 無料
- 100,000回 / 日
- CPU時間 10ms / 呼び出し
- メモリ 128MB
- 向いていること: APIキー隠蔽、レート制限、CORS、軽いチェック、中継
- 向いていないこと: 重い辞書フィルタ、形態素解析、重い匿名化

### 6.2 Cloud Run 無料枠
- 2,000,000回 / 月、180,000 vCPU秒、360,000 GiB秒
- メモリは最大32GBまで選べる
- 向いていること: Pythonでの前処理、辞書抜粋、匿名化、プロンプト組み立て、LLM呼び出し、ストリーミング
- 注意点: 課金アカウントの紐付けが必要。無料枠は請求アカウント単位で共有。コールドスタートで100〜500ms遅れることがある

### 6.3 Vercel Functions Hobby 無料
- 1,000,000回 / 月、Active CPU 4時間、メモリ 360 GB時間、最大300秒
- 個人の非商用プロジェクトのみ
- 公開アプリとして商用や団体公開を想定するなら、Hobbyは候補から外す

### 6.4 選定方針
- まずは Cloud Run だけで動かす
- ユーザー数が増えて濫用対策が必要になったら、Workers を入口に追加する
- Vercel は、非商用制限のため、公開用には使わない

### 6.5 容量の目安
- 1人が1日50ターン話すとして、Workers 10万回 / 日は約2,000人分
- Cloud Run 200万回 / 月は約1,300人分
- プロトタイプや小規模公開なら、無料枠で収まる

### 6.6 アプリが重くならないための方針
- フロントは数百KB程度に保つ
- 辞書は全部読まない。必要なモードだけ遅延読み込み
- LLMや形態素解析はフロントに置かない
- 重い処理は Cloud Run 側に固定する

## 7. 録音とプライバシー

- 録音は当たり前になりつつある。機関や場面でルールが違う
- 緊急時は同意条件を外せる場合がある。仕様として明示する
- 録音の有無で暴言が正当化されることはない
- 生音声は原則保存しない。テキストも、改善に使う場合のみ、匿名化して保存する
- 録音の保持期間と削除方法は、公開前に決める

## 8. GitHub環境

### 8.1 リポジトリ方針
- 公開リポジトリと非公開リポジトリを分ける
- 写真や個人情報を GitHub に置かない
- GitHubは一時的なAI作業場。使い終わったら消す

### 8.2 次回: GitHub環境構築の手順
1. リポジトリを作成する。公開用フロントと、非公開の辞書、設計資料を分ける
2. Pages の配信設定をする。フロントは Pages から配る
3. Secrets に LLM APIキーを登録する。フロントにキーを置かない
4. Actions で、辞書の定期更新と、フロントのビルドを設定する
5. ブランチ運用を決める。main、dev、feature の使い方を決める
6. README と進捗ファイルを置く。このファイルをリポジトリ直下に置く
7. Cloud Run と Workers の接続確認をする。Pages からバックエンドを呼べることを確認する

### 8.3 ファイル構成案
```
shoulder-parakeet/
  README.md
  docs/
    plan.md  # このファイル
    spec-modes.md
    spec-cloud-ai.md
  frontend/
    index.html
    app.js
    styles.css
    dict/
      manifest.json
      couple.json
      workplace.json
  backend/
    main.py
    prompt_templates/
    safety_rules.json
  .github/
    workflows/
      deploy-pages.yml
      update-dict.yml
```

## 9. 公開までの全工程

### フェーズ0: 環境構築
- [x] GitHubリポジトリ作成: https://github.com/rayvisionkobe-collab/shoulder-parakeet
- [x] Pages 設定: https://rayvisionkobe-collab.github.io/shoulder-parakeet/ 動作確認済み
- [x] README 小文字化済み
- [ ] Secrets 登録
- [ ] Actions 設定
- [ ] ローカル開発環境の確認
- [ ] Cloud Run ビルド成功: 2026-12-01 時点で失敗、Developer Connect 403 で停止中

### フェーズ1: 設計確定
- [x] 6モードの v1 スコープ確定
- [x] 3モードの v2 延期確定
- [x] 表示ルール確定: バーなし、1文字フェードイン、自動送り、1最適解
- [x] 安全ルール確定: 侮辱非復唱、土下座拒否、警察予告なし
- [ ] 遅延予算の確定: 音声認識、LLM、音声合成の合計
- [ ] 録音の保持期間と削除方法の確定

### フェーズ2: フロント実装
- [ ] 入力統一、モード表示、フェードイン表示
- [ ] 会話ログ表示
- [ ] 開発者管理画面: 失敗ログ表示
- [ ] モバイルレイアウト確認
- [ ] 辞書の遅延読み込み実装

### フェーズ3: バックエンド実装
- [ ] Cloud Run プロキシ作成
- [ ] 匿名化、伏せ字化の実装
- [ ] 辞書抜粋とプロンプト組み立て
- [ ] LLM ストリーミング呼び出し
- [ ] 出力チェック: 脅迫表現、モード矛盾の確認
- [ ] Workers によるレート制限とCORS

### フェーズ4: モード別検証
- [ ] 夫婦: 限界、実家、家事の3例
- [ ] 親子げんか: 2例
- [ ] 職場: ホワイトハラスメント含む2例
- [ ] 接客: 魚バーガー事例
- [ ] カスハラ: レベル1、2、3
- [ ] 詐欺: 電話、訪問、銀行、ウイルス、暗番号
- [ ] 過去入力の漏れがないか確認
- [ ] 侮辱語の復唱がないか確認

### フェーズ5: 辞書とプロンプト整備
- [ ] モード別辞書の初版作成
- [ ] プロンプトテンプレートのバージョン管理
- [ ] Actions による辞書定期更新
- [ ] 失敗ログからの辞書改善フロー

### フェーズ6: 公開準備
- [ ] 利用規約、プライバシーポリシーの作成
- [ ] 録音と個人情報の説明文の作成
- [ ] 連絡先の確認: SOS47、#9110、188 のリンク確認
- [ ] 負荷テスト: 無料枠での想定人数での確認
- [ ] セキュリティ確認: APIキー漏れ、個人情報漏れの確認

### フェーズ7: 公開と運用
- [ ] Pages で公開
- [ ] 初期ユーザーでの検証
- [ ] 失敗ログの確認と改善
- [ ] v2 モードの検討開始

## 10. 進捗

### 10.1 完了済み
- 6モードの v1 スコープ確定
- プロトタイプの画面: 6モード、フェードイン、自動送り、会話ログ、開発者管理画面
- カスハラの3レベル対応
- 接客の魚バーガー対応: 実現可能性、価格、時間、アレルギー、品質保証、個人店とチェーンの違い
- 夫婦の限界、実家、家事の対応
- 詐欺の電話と訪問の区別、銀行、ウイルス、暗番号のパターン A-prime 対応
- ハイブリッドAI設計: Pages と Actions の辞書更新、Cloud Run と Workers の比較

### 10.2 進行中
- クラウドAI利用の仕組みの設計
- GitHub環境の構築: リポジトリ作成済み、Pages 確認済み
- 外部バックエンドの確定: Workers と Cloud Run の組み合わせ、まずは Cloud Run だけで動かす方針で進行中
- LLMの確定: リアルタイム音声の遅延とコストの検証
- Cloud Run 構築: 2026-12-01 に Developer Connect 接続まで進み、ビルドで 403 で停止中

### 10.3 未着手
- Cloud Run の実装の完了: ビルド成功、BACKEND_URL 接続確認、/health 確認が残っている
- 辞書の初版作成
- 辞書の初版作成
- モード別検証の体系的なテスト
- 利用規約とプライバシーポリシー
- 公開

## 11. 未決定事項

- 外部バックエンド: Workers と Cloud Run の併用か、Cloud Run のみか
- LLM: 速いモデルと深いモデルの組み合わせ
- 遅延予算: 合計で何msまで許容するか
- 録音の保持期間: 保存するか、保存しないか、保存するなら何日か
- 辞書の更新頻度: 毎日か、週1回か
- 公開形態: 個人公開か、団体連携か

## 12. 次回セッションの開始手順

次回は、2026-12-01 の停止地点から進める。GitHub環境の構築は終わっているので、やり直さない。

1. Google Cloud Console を開く
2. IAM と管理 > IAM を開く
3. Cloud Build サービスアカウント `335328551935@cloudbuild.gserviceaccount.com` に Developer Connect GitHub Connection User の権限が付いているか確認する。付いていなければ付ける
4. 権限付与から 1〜2分待つ
5. Cloud Run のサービス画面に戻り、編集して新しいリビジョンをデプロイから、もう一度デプロイを押す
6. ビルドログで FETCHSOURCE が成功になるか確認する
7. ビルドが成功したら、Cloud Run の URL を控える
8. フロントの BACKEND_URL を `https://<Cloud Run URL>/api/chat` に変える
9. `https://<Cloud Run URL>/health` が `{"ok": true}` を返すか確認する
10. 公開ページで AI 返答が動くか確認する

このファイルが、開発の起点になる。

## 13. 2026-12-01 Cloud Run 構築作業の全記録

要約なしで、当日の操作、表示文、エラー文、修正内容をそのまま残す。ここが次回の開始地点である。

### 13.1 開始時点の状態

- GitHub リポジトリは作成済みであった。URL は `https://github.com/rayvisionkobe-collab/shoulder-parakeet` である。
- 公開ページは動作確認済みであった。URL は `https://rayvisionkobe-collab.github.io/shoulder-parakeet/` である。
- README の大文字小文字の修正は済んでいた。lowercase に変更済みであった。
- Cloud Run のサービス作成で、課金とサービス作成のところで止まっていた。ブラウザとファイル操作のみで進める方針であった。コマンドプロンプトは使わない方針であった。
- 前回、GitHub の許可を全部のリポジトリにしてしまい、直して `shoulder-parakeet` だけに絞る作業を終えたところであった。

### 13.2 Developer Connect のポップアップが出た

Cloud Run のサービス作成画面で、リポジトリからのビルドを選んだときに、ポップアップが出た。

ポップアップの表示内容は、次の通りであった。

- Developer Connect is managed service
- Code must listen on $PORT
- To build, repo must include Dockerfile or source for Go, Node.js, Python, Java, .NET Core, Ruby.
- 1 Source repository
- Repository
- 2 Build configuration

このポップアップでは、2つだけ入れれば終わるということで進めた。

### 13.3 ポップアップへの入力内容

1. ソース リポジトリ

- リポジトリの欄を押す
- 接続がまだない場合は、接続を作成や新しい接続が出る。そこを押して、GitHub の許可画面で許可する
- 繋がったら、こう選ぶ
  - リポジトリ: `rayvisionkobe-collab/shoulder-parakeet`
  - ブランチ: `main`
- リポジトリの一覧に出てこないなら、接続がまだできていない合図である

2. ビルド構成

- ビルド構成の欄を押す
- ビルドの種類: `Dockerfile`
- Dockerfile の場所: `backend/Dockerfile`
- ビルドコンテキスト: `backend`
- `Buildpacks` と `Dockerfile` の2つが出たら、`Dockerfile` の方を選ぶ。Buildpacks にすると、バックエンドの作りと合わなくなる

ポップアップの上の文について、`コードは $PORT で HTTP リクエストをリッスンする必要があります` と書いてあったが、ここのバックエンドはもう $PORT で聞く作りになっているので、気にしなくて大丈夫ということで進めた。

1 と 2 を入れたら、ポップアップの一番下に出ている完了や接続やデプロイを押す。押したら、元のサービス作成の画面に戻る。戻ったら、そのまま下まで進んで作成を押すだけ、というところまで進めた。

### 13.4 補足: Dockerfile の場所の組み合わせについての後からの気づき

後から、ビルド失敗の原因を調べる中で、次の組み合わせの話が出た。まだビルド成功で検証できていないので、確定ではなく、確認事項として残す。

- ビルドコンテキスト: `backend`
- Dockerfile の場所: `backend/Dockerfile`

この組み合わせだと、ビルドが `backend/backend/Dockerfile` を探しに行って、見つからずに失敗する可能性がある。

正しいのは、次のどちらかである。

A. コンテキストが backend の場合
- ビルドコンテキスト: `backend`
- Dockerfile の場所: `Dockerfile`

B. コンテキストがリポジトリ全体の場合
- ビルドコンテキスト: `.` または空欄
- Dockerfile の場所: `backend/Dockerfile`

2026-12-01 のビルドは、後述の 403 で FETCHSOURCE の段階で止まったので、Dockerfile の二重パスの問題が実際に起きたかどうかは、まだ確認できていない。次回、FETCHSOURCE が成功した後に、もし Dockerfile not found や COPY failed が出たら、ここを直す。

Dockerfile の中身の確認方法も残す。

1. `https://github.com/rayvisionkobe-collab/shoulder-parakeet` を開く
2. `backend` を押す
3. `Dockerfile` を押す
4. 中の `COPY` の行を見る
- `COPY requirements.txt` と書いてあれば、コンテキストは `backend` が正解である
- `COPY backend/requirements.txt` と書いてあれば、コンテキストは `.` が正解である

### 13.5 GitHub の OAuth トークンのリクエストのポップアップが出た

次に、次のポップアップが出た。

- タイトル: Google Developer Connect
- 内容: GitHub の OAuth トークンのリクエスト
- 内容: プロジェクト shoulder-parakeet が GitHub の OAuth トークンをリクエストしています。続行すると、トークンは Secret Manager に保存され、Developer Connect の GitHub 接続 connection-bvq3eb6 で使用できるようになります。
- 内容: 1 人のユーザーに属するアカウントではなく、共有アカウント（いわゆる「bot アカウント」）を使用して、この認証を行うことをおすすめします。このステップで生成される認証トークンは、Secret Manager で十分な IAM 権限を持っているすべてのユーザーがアクセスできるためです。

この表示は、チームで使うときの注意書きである。内容はこうである。

- GitHub のトークンを Google 側の Secret Manager に保存する
- そのトークンで、Cloud Run が GitHub からコードを取ってきてビルドする
- そのプロジェクトで IAM 権限を持っている人全員が、そのトークンを使える状態になる

つまり、他の人が同じ Google Cloud プロジェクトに入っていると、その人にもトークンが見えるよ、という注意である。

今のプロジェクトは自分一人だけなので、この心配は要らない。自分の GitHub で進めて大丈夫ということで、理解した上で続行を押してよいと判断した。

理解した上で続行を押した後、次に GitHub の許可画面が出る。そこでこうする。

- `Authorize` / `許可する` を押す
- リポジトリの許可は `Only select repositories` で `shoulder-parakeet` だけ選ぶ
- 全部のリポジトリを許可しなくても、今回の分だけで動く

### 13.6 間違えて全部の許可をしてしまった

実際には、GitHub の許可画面で、間違えて全部の許可をしてしまった。

全部の許可にしても、コードが公開されたり、消されたりはしない。Google 側がビルドのときに読める範囲が広がっただけである。自分一人だけのプロジェクトなら、今すぐ危険というわけではない。

ただ、せっかくなので、今のうちに `shoulder-parakeet` だけに絞っておくことにした。

直し方は、次の通りであった。

1. GitHub を別タブで開く
2. 右上の自分のアイコンを押して Settings を開く
3. 左のメニューで Applications を押す
4. Installed GitHub Apps のタブを開く
5. その中にある Google Cloud / Developer Connect を探して Configure を押す
6. Repository access で Only select repositories を選ぶ
7. `shoulder-parakeet` だけを選んで Save を押す

リポジトリが個人ではなく `rayvisionkobe-collab` の組織の下にあるので、個人の方に出てこない場合は、こっちで見る。

`https://github.com/organizations/rayvisionkobe-collab/settings/installations`

ここにも同じ Google Cloud の項目が出る。そこから同じように Only select repositories に変えられる。

もし見つからない場合、そのまま進んでも、今回のビルドは動く。後で直しても大丈夫である。

全部許可してしまったからといって、作り直しは要らない。

### 13.7 修正完了の報告

修正が完了したという報告があった。修正ありがとうございます。これで大丈夫です、ということで、さっきのポップアップに戻った。

1. ソース リポジトリのところで、リポジトリを `rayvisionkobe-collab/shoulder-parakeet`、ブランチを `main` で選び直す
2. ビルド構成のところで、こう入れる
   - ビルドの種類: `Dockerfile`
   - Dockerfile の場所: `backend/Dockerfile`
   - ビルドコンテキスト: `backend`
3. ポップアップの一番下の完了や接続を押す
4. 元のサービス作成の画面に戻ったら、一番下までスクロールして作成を押す
5. 作成を押すとビルドが始まって、数分で URL が出る。その URL が出たら、次は公開ページ側の BACKEND_URL をその URL に変えるだけ、というところまで進めた。

### 13.8 エラーが出た

作成を押した後、エラーが出た。

表示は、次の通りであった。

- リポジトリからのビルドとデプロイ （ログを表示）
- 失敗。詳細: Build failed; check build logs for details

### 13.9 ビルドログの全文

ログを表示を押して確認したビルドログの全文は、次の通りであった。要約せず、そのまま残す。

```
starting build "e368f30f-685b-408b-8cd2-7e1faa86000d" using release legacy
FETCHSOURCE
ERROR
ERROR: error fetching DeveloperConnect credentials: googleapi: Error 403: Permission 'developerconnect.gitRepositoryLinks.fetchReadToken' denied on resource '//developerconnect.googleapis.com/projects/335328551935/locations/asia-northeast1/connections/connection-bvq3eb6/gitRepositoryLinks/rayvisionkobe-collab-shoulder-parakeet' (or it may not exist). Remediate access with this Troubleshooter URL or share it with your administrator - https://console.cloud.google.com/iam-admin/troubleshooter/summary;errorId=CiQwMWEyMmQwNi04MzA4LTc4NjctODgzOC0zOGRmZjgyODJiYzESiAFwcm9qZWN0cy8zMzUzMjg1NTE5MzUvbG9jYXRpb25zL2FzaWEtbm9ydGhlYXN0MS9jb25uZWN0aW9ucy9jb25uZWN0aW9uLWJ2cTNlYjYvZ2l0UmVwb3NpdG9yeUxpbmtzL3JheXZpc2lvbmtvYmUtY29sbGFiLXNob3VsZGVyLXBhcmFrZWV0 .
Details:
[
  {
    "@type": "type.googleapis.com/google.rpc.ErrorInfo",
    "domain": "developerconnect.googleapis.com",
    "metadata": {
      "error_info_id": "CiQwMWEyMmQwNi04MzA4LTc4NjctODgzOC0zOGRmZjgyODJiYzESiAFwcm9qZWN0cy8zMzUzMjg1NTE5MzUvbG9jYXRpb25zL2FzaWEtbm9ydGhlYXN0MS9jb25uZWN0aW9ucy9jb25uZWN0aW9uLWJ2cTNlYjYvZ2l0UmVwb3NpdG9yeUxpbmtzL3JheXZpc2lvbmtvYmUtY29sbGFiLXNob3VsZGVyLXBhcmFrZWV0",
      "permission": "developerconnect.gitRepositoryLinks.fetchReadToken",
      "resource": "projects/335328551935/locations/asia-northeast1/connections/connection-bvq3eb6/gitRepositoryLinks/rayvisionkobe-collab-shoulder-parakeet",
      "troubleshooter_url": "https://console.cloud.google.com/iam-admin/troubleshooter/summary;errorId=CiQwMWEyMmQwNi04MzA4LTc4NjctODgzOC0zOGRmZjgyODJiYzESiAFwcm9qZWN0cy8zMzUzMjg1NTE5MzUvbG9jYXRpb25zL2FzaWEtbm9ydGhlYXN0MS9jb25uZWN0aW9ucy9jb25uZWN0aW9ucy9jb25uZWN0aW9ucy9jb25uZWN0aW9uLWJ2cTNlYjYvZ2l0UmVwb3NpdG9yeUxpbmtzL3JheXZpc2lvbmtvYmUtY29sbGFiLXNob3VsZGVyLXBhcmFrZWV0"
    },
    "reason": "IAM_PERMISSION_DENIED"
  }
]
, forbidden
```

### 13.10 エラーの意味

これは Dockerfile の問題ではない。権限の問題である。ログがはっきり言っている。

`developerconnect.gitRepositoryLinks.fetchReadToken` がない、というエラーである。つまり Cloud Build が GitHub からコードを取ってくるためのトークンを、Developer Connect から取り出せていない。

接続を作っただけでは、Cloud Build のサービスアカウントにその権限が自動で付かないことがある。ここで付ける。コマンドは要らない。ブラウザだけである。

### 13.11 IAM で権限を付ける手順として案内した内容

1. IAM を開く

Google Cloud Console の上の検索で `IAM` と入れて、IAM と管理 > IAM を開く。

2. アクセスを許可を押す

上の方にある アクセスを許可 / GRANT ACCESS を押す。

3. こう入れる

新しいプリンシパル の欄に、これを貼る。

`335328551935@cloudbuild.gserviceaccount.com`

これが、このプロジェクトの Cloud Build のアカウントである。プロジェクト番号がログにあった `335328551935` と一致する。

4. ロールを選ぶ

ロールを選択 の欄に、こう入れて検索する。

`Developer Connect`

出てきた中から、これを選ぶ。

Developer Connect GitHub Connection User

これが `fetchReadToken` の権限を持つロールである。もしこれが出てこない場合は、Developer Connect Connection User の方でも大丈夫である。両方付けても大丈夫である。

5. 保存する

保存を押す。

これで、Cloud Build が Developer Connect の接続からトークンを取れるようになる。

6. もう一度ビルドする

1〜2分待ってから、Cloud Run のサービス画面に戻って、編集して新しいリビジョンをデプロイ から、もう一度 デプロイ を押す。

今度はログがこう変わる。

- 最初は `FETCHSOURCE` が成功になる
- その後に `BUILD` が始まる

もしまた同じ 403 が出たら、同じ IAM の画面で、自分の Gmail アカウントにも同じロールを1つ付けてみる。自分のアカウントが接続を使う権限も要る場合がある。

この 403 は、GitHub の許可を全部から1つに絞ったことが原因ではない。Cloud Build 側の IAM が足りなかっただけなので、接続の作り直しは要らない。

### 13.12 ロールの検索で、他の項目が出てくるという報告

実際に IAM でロールを検索したときに、`Developer Connect GitHub Connection User` ではなく、他の項目が出てくる、という報告があった。

そのロール、IAM の検索だと出にくい。名前を全部入れて検索すると、他のものに紛れる。

Developer Connect の方から付けると、Developer Connect のロールだけに絞られて見つけやすい、ということで、次の手順を案内した。

Developer Connect の方から付ける

1. Console の上の検索で `Developer Connect` と入れて、Developer Connect を開く
2. Connections / 接続 を押す
3. `connection-bvq3eb6` を押す
4. 上のタブの 権限 / PERMISSIONS を押す
5. アクセスを許可 / GRANT ACCESS を押す
6. 新しいプリンシパルにこれを入れる
   `335328551935@cloudbuild.gserviceaccount.com`
7. ロールのところは、全部の名前を入れないで、こうだけ入れる
   ` GitHub Connection`

ここに出てくる候補の中に、こういうのがある。

- Developer Connect GitHub Connection User
- 日本語表示だと Developer Connect GitHub 接続ユーザー

これを選んで 保存 を押す。

それでも出てこない場合

同じ場所で、これでも大丈夫である。

Developer Connect Connection Admin

こちらにも `fetchReadToken` の権限が入っている。自分一人だけのプロジェクトなら、Admin を付けても問題ない。後で絞りたくなったら、またここから変えられる。

IAM の方で探す場合は、検索欄に `developerconnect.gitRepositoryLinkUser` と入れると、ID で直接出る。タイトルではなく、ID の方で探すのが確実である。

付け終わったら、1〜2分待って、Cloud Run からもう一度 デプロイ を押す。

### 13.13 connection-bvq3eb6 を押したときの画面

`connection-bvq3eb6` を押すと、こういう画面が出た。

- 接続の詳細
- connection-bvq3eb6
- ロケーション: asia-northeast1
- プロバイダ: GitHub
- URL: https://github.com
- プロバイダ認証アカウント: rayvisionkobe-collab
- ステータス: 有効
- データ所在地: 無効
- GitHub アプリ: Developer Connect
- リポジトリ
- 追加設定
- リポジトリ
- フィルタ
- 名前
- URL
- rayvisionkobe-collab-shoulder-parakeet / rayvisionkobe-collab/shoulder-parakeet
- Agent Engine へのデプロイ
- Agent Engine でソースコードからビルドしてデプロイします
- Firebase App Hosting
- Firebase App Hosting を使用してソースコードをビルドしてデプロイします

この画面で合っている。接続自体はちゃんとできている。

- ステータス: 有効
- 認証アカウント: rayvisionkobe-collab
- リポジトリ: `shoulder-parakeet` だけ

さっきの修正が効いている。ここはもう触らなくて大丈夫である。

権限はこの画面にはない。IAM の方で付ける。

### 13.14 IAM で付ける、確実な探し方として再度案内した内容

1. Console の上の検索で `IAM` と入れて、IAM と管理 > IAM を開く
2. アクセスを許可 を押す
3. 新しいプリンシパルにこれを入れる
   `335328551935@cloudbuild.gserviceaccount.com`
4. ロールのところは、名前を全部入れないでください。ID の一部だけ入れる
   `gitRepositoryLinkUser`

   これで1つだけ出る。
   Developer Connect GitHub Connection User
   `roles/developerconnect.gitRepositoryLinkUser`

5. それを選んで 保存 を押す

名前で探すと他のものに紛れるので、ID の `gitRepositoryLinkUser` で探すのが確実である。日本語表示でも、ID は英語のまま出る。

それでも出てこない場合

同じ場所で、こう入れる。

`Connection Admin`

出てくる Developer Connect Connection Admin を選んで保存でも大丈夫である。こちらにも `fetchReadToken` の権限が入っている。自分一人だけのプロジェクトなら、これで進めて大丈夫である。

もう1つの方法

さっきのエラーログにあった Troubleshooter の URL を開くと、不足している権限と付与のボタンがそのまま出る。IAM の検索がうまくいかないときは、そちらから付ける方が早い。

付け終わったら、1〜2分待って、Cloud Run からもう一度 デプロイ を押す。今度は `FETCHSOURCE` が成功になるはずである。

### 13.15 2026-12-01 の停止地点

時間が来た。今日はここまでである。2026-12-01 は、ここでエラーが出て、進めないところまでであった。

停止地点は、次の通りである。

- IAM で Cloud Build サービスアカウントへの権限付与が、まだ完了していない
- Developer Connect の接続自体は有効で、リポジトリは `shoulder-parakeet` だけに絞れている
- Cloud Run のビルドは、FETCHSOURCE の 403 で止まっている
- Dockerfile の二重パスの可能性は、まだ検証できていない。FETCHSOURCE が成功してから確認する
- 次回は、IAM の権限付与の続きから始める。接続の作り直しは要らない。GitHub の許可の絞り直しも要らない。

### 13.16 次回に残っていること

- IAM で `335328551935@cloudbuild.gserviceaccount.com` に `roles/developerconnect.gitRepositoryLinkUser` または `Developer Connect Connection Admin` を付ける
- 1〜2分待って、Cloud Run で再デプロイする
- FETCHSOURCE 成功を確認する
- もし Dockerfile not found や COPY failed が出たら、13.4 の A または B に直す
- ビルド成功後、Cloud Run の URL を控える
- フロントの BACKEND_URL を `https://<Cloud Run URL>/api/chat` に変える
- `https://<Cloud Run URL>/health` が `{"ok": true}` を返すか確認する
- 公開ページで AI 返答が動くか確認する
- 課金アプローチの判断は、Cloud Run が動いてから改めて決める。Cloud Run で予算アラートと最大インスタンス 1 で続けるか、Render に切り替えるかは、まだ決めていない


