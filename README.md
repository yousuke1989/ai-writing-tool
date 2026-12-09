# ✍️ AIライティングツール（個人用）

Python + Streamlit + Gemini API で作った、文章まわりの作業をひとまとめにしたAIアシスタントです。
データベース・ログイン機能はありません（個人のローカル利用を想定）。

## 機能

| グループ | ツール | できること |
|---|---|---|
| 書く | ブログ記事作成 | テーマ → 構成案（編集可）→ 本文。FAQ・メタディスクリプション等も追加可能 |
| 書く | メール返信作成 | 受信メールを貼るだけで、方向性・関係性・丁寧さに合った返信を最大3案 |
| 書く | SNS投稿作成 | X / Instagram / Threads / LinkedIn など媒体ごとのルールで投稿文を作成 |
| 書く | タイトル・キャッチコピー | 記事タイトル・メール件名・コピーなどを最大20案＋おすすめ3選 |
| 整える | 要約 | テキスト貼り付け / ファイル（txt・md・pdf・csv）/ URL から、6種類の形式で要約 |
| 整える | 校正・推敲 | 誤字脱字チェック〜しっかり推敲まで3段階。修正点を表で表示 |
| 整える | リライト・言い換え | トーン・長さ・対象読者を変えて書き直し（複数パターン可） |
| 整える | 翻訳 | 13言語。用語指定・訳のポイント解説・逆翻訳チェック付き |
| その他 | フリーチャット | 形式にとらわれず文章の相談ができるチャット |
| その他 | 生成履歴 | セッション中の生成結果を検索・一括ダウンロード |

**全ツール共通**
- 生成結果のストリーミング表示、コピー用テキスト、Markdownダウンロード
- 「もっと短く」などの指示で、結果を会話の続きとして修正・再生成
- サイドバーでモデル選択（APIから利用可能なモデルを自動取得）・temperature調整
- 「共通の追加指示」に文体の好みを書くと全ツールに反映

## セットアップ

```powershell
# 1. 仮想環境（作成済みなら不要）
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. APIキーの設定（https://aistudio.google.com/apikey で取得）
copy .env.example .env
# .env を開いて GEMINI_API_KEY=... を書き換える

# 3. 起動
streamlit run app.py
```

ブラウザで http://localhost:8501 が開きます。`.env` を作らずに、サイドバーへ直接APIキーを貼り付けても使えます。

## ディレクトリ構成

```
app.py                  # エントリーポイント（サイドバー設定・ホーム・ページ遷移）
writer/
  llm.py                # Gemini API 呼び出し（ストリーミング・モデル一覧・エラー整形）
  ui.py                 # 共通UI（生成→結果表示→修正→履歴）
  tools/
    __init__.py         # ツールの登録一覧
    blog.py, email_reply.py, summarize.py, proofread.py, rewrite.py,
    translate.py, sns.py, headline.py, chat.py, history.py
```

## 新しいツールを追加する

1. `writer/tools/xxx.py` を作り、入力フォームを書いて `ui.generate(KEY, NAME, prompt, system=SYSTEM)` と `ui.show_result(KEY, NAME)` を呼ぶ `render()` を定義する
2. `writer/tools/__init__.py` の `TOOLS` に1行追加する

ストリーミング・コピー・ダウンロード・修正再生成・履歴は自動で付きます。

## 注意

- 生成履歴はブラウザのセッション内だけで保持され、再読み込みすると消えます。残したいものはダウンロードしてください。
- `.env` は `.gitignore` 済みです。APIキーを公開リポジトリに含めないよう注意してください。
