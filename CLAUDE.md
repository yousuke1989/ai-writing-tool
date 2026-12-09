# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## プロジェクト概要

個人用のAIライティングツールです。ブログ記事作成、メール返信、要約、校正、リライト、翻訳、SNS投稿、タイトル案、フリーチャットを1つのアプリにまとめています。技術スタックは Python + Streamlit + Gemini API です。SDKは `google-genai`（`from google import genai`）を使います。

ローカルで1人が使う前提のため、**データベースと認証はありません**。ユーザーから依頼がない限り、この方針を維持してください。UIの文言とプロンプトはすべて日本語です。ユーザーとのやり取りも日本語で行います。

## 開発ルール

### 方針・技術スタック

- 技術スタックは **Python + Streamlit + Gemini API** に固定します。別のLLMやフレームワーク（OpenAI、LangChain、FastAPI など）は、ユーザーの依頼なしに導入しないでください。
- Gemini SDK は `google-genai` を使います。旧SDKの `google-generativeai` は使わないでください。
- データベース、ログイン、ユーザー管理は追加しません。データはセッション内（`st.session_state`）だけで保持します。ファイル保存などで永続化が必要になった場合は、実装前にユーザーに確認してください。
- ライブラリを追加したら `requirements.txt` に追記し、`.venv` にインストールしてください。

### コードの書き方

- Gemini API の呼び出しは `writer/llm.py` に集約します。各ツールから `genai` を直接呼ばないでください。
- 新しいツールは「1ツール1ファイル」です。`writer/tools/` に作成して `TOOLS` に登録してください。生成・結果表示には `ui.generate` / `ui.show_result` を使い、コピー・ダウンロード・修正・履歴の処理を個別に作り直さないでください。
- `session_state` のキーとウィジェットの `key` は、ツールの `KEY` を接頭辞にしてツール間で重複させないでください（例：`blog_outline`、`email__result`）。
- モデル名をツール側にハードコードしないでください。モデルはサイドバーの設定（`ui.get_settings().model`）から使います。固定のモデル名を書いてよいのは `llm.FALLBACK_MODELS` と `pick_default_model` だけです。
- APIキーはコードに書きません。`.env`（gitignore済み）、`st.secrets`、サイドバーの入力欄のいずれかから読み込みます。
- Streamlit の非推奨APIは使わないでください。例：`use_container_width=True` ではなく `width="stretch"` を使います。

### UI・プロンプトの統一ルール

- UIの文言、プロンプト、エラーメッセージはすべて日本語にします。
- 各ツールのページ冒頭は `ui.page_header("絵文字 ツール名", "説明文")` で始めます。
- 必須入力のラベルには ` *` を付けます。メインの実行ボタンは `type="primary"` にし、必須入力が空のときは `disabled` にします。
- ボタンのアイコンは Material アイコン（`:material/xxx:`）を使います。
- プロンプトは「依頼文 → `## 条件`（箇条書き）→ 元の文章を `"""` で囲む」の構成にそろえます。
- ツールの `SYSTEM` プロンプトには役割と出力形式だけを書きます。「前置きを書かない」「Markdownで出力」などの共通ルールは `BASE_SYSTEM_INSTRUCTION` にあるので、重複させないでください。
- 事実を捏造させないための指示を入れてください。例：不確かな数値には「※要確認」と注記させる。メールの不明な日時などは【日時】のような空欄として残させる。

### 変更後の確認

- 変更後は、少なくとも `py_compile` での構文チェックと、AppTest でのページ表示確認を行います（手順は「テスト」の節を参照）。
- テストで本物の Gemini API を呼ばないでください（利用上限とAPIキーを消費するため）。
- 起動確認でサーバーを立ち上げた場合は、終わったら停止してください。

### ユーザーとのやり取り

- ユーザーはプログラミング初心者です。説明は日本語で、専門用語をできるだけ避けて書いてください。
- 操作方法を説明するときは、PowerShell のコマンドだけを示さず、ダブルクリック（`start.bat`）やブラウザでの操作など、初心者でも実行できる手順を優先してください。
- アプリを使う人はユーザー本人だけです。管理画面や複数ユーザー対応など、個人利用に不要な機能は提案・追加しないでください。

## コマンド

Windows環境、Python 3.14 です。仮想環境は `.venv/` にあります。

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py            # http://localhost:8501（headless設定のためブラウザは自動では開かない）
python -m py_compile app.py writer/*.py writer/tools/*.py   # 簡易的な構文チェック
```

- `start.bat` はユーザーがダブルクリックで起動するためのファイルです。`.venv\Scripts\python.exe -m streamlit run app.py` をポート8501で起動し、ブラウザも開きます。中身は**ASCII文字だけ**で書いてください。プロジェクトのパスに日本語が含まれるため、日本語を書くとcmdの文字コードの問題で壊れます。
- APIキーは次のいずれかから読み込みます。
  - `.env` の `GEMINI_API_KEY`（または `GOOGLE_API_KEY`）。書式は `.env.example` を参照
  - `st.secrets`
  - サイドバーの入力欄
- 出力に日本語や絵文字が含まれます。print するPythonスクリプトを実行するときは `PYTHONIOENCODING=utf-8` を付けてください。付けないとcp932のコンソールで `UnicodeEncodeError` になります。

### テスト

テストスイートはありません。動作確認には `streamlit.testing.v1.AppTest` を使います。テスト用には、次の処理をするラッパーのエントリースクリプトを用意します。

1. `writer.llm.stream_text` を偽のジェネレーターに差し替える（APIは呼ばない）
2. `writer.llm.list_models` を差し替える
3. `st.navigation` を、クエリパラメータで指定したツールの `render()` を `.run()` で呼ぶスタブに置き換えてから、`app.py` を `exec` する

このアプリでは `AppTest.switch_page` は**使えません**。ページがファイルではなく、`st.Page` に渡した関数だからです。テストでウィジェットを取得するときは、インデックスではなく `label` で選んでください。サイドバーのAPIキー欄などが混ざるため、インデックスはずれます。

## アーキテクチャ

### エントリーポイント（`app.py`）

1. 最初にサイドバーを描画します。
2. `writer.ui.Settings`（api_key, model, temperature, user_instruction）を作り、`st.session_state["settings"]` に保存します。
3. `TOOLS` の登録一覧から `st.Page` を作り、「書く / 整える / その他」のグループに分けて `st.navigation(...).run()` を呼びます。

ホーム画面も `app.py` の中で定義しています。各ページへのリンクには、モジュールレベルの `pages` 辞書を使います。

### ツールの登録（`writer/tools/__init__.py`）

`TOOLS: list[Tool]` が唯一の登録先です。ツールを追加するときは、次の2つを行います。

1. `writer/tools/<name>.py` を作り、`render()` を定義する
2. `TOOLS` に `Tool(...)` を1行追加する（`url_path` は他のツールと重複させない）

### 各ツールモジュールの書き方

各ツールは `KEY`、`NAME`、ツール固有の `SYSTEM` プロンプトを定義します。フォームの入力からプロンプトを組み立て、次の2つを順に呼びます。

```python
ui.generate(KEY, NAME, prompt, system=SYSTEM, title=...)
ui.show_result(KEY, NAME, filename=...)
```

### 共通の生成処理（`writer/ui.py`）

- **`stream_to_screen(messages, system)`**
  - 一時的な `st.empty()` コンテナに `st.write_stream` で出力を流し、終わったらコンテナを消します。
  - 完成したテキストを返します。エラーの場合はエラーを表示して `None` を返します。
- **`generate()`**
  - ツールごとの状態を次のキーで保存します。
    - `f"{KEY}__result"`：生成結果
    - `f"{KEY}__conv"`：メッセージのリスト
    - `f"{KEY}__system"`：システムプロンプト
  - 結果を `st.session_state["history"]` にも追加します。
- **`show_result()`**
  - プレビュー、コピー用の `st.code` 表示、ダウンロードとクリアのボタン、「修正」フォームを表示します。
  - 修正フォームは、保存済みの会話に修正指示を追加して再生成し、`st.rerun()` します。

この仕組みがあるため、どのツールにも修正・コピー・ダウンロード・履歴の機能が自動で付きます。

### Gemini との通信（`writer/llm.py`）

Geminiと通信するのはこのモジュールだけです。

- メッセージは `{"role": "user"|"model", "text": ...}` の形式で扱い、送信時に `types.Content` へ変換します。
- システムプロンプトは `build_system_instruction` で、次の3つを順につなげて作ります。
  1. `BASE_SYSTEM_INSTRUCTION`
  2. ツールの `SYSTEM`
  3. サイドバーの「共通の追加指示」
- `list_models` は、generateContent に対応したGeminiモデルをAPIから取得します。取得できない場合は `FALLBACK_MODELS` を使います。
- `describe_error` は、`errors.APIError` のステータスコードを日本語のメッセージに変換します。

### 例外的なツール

`chat.py` と `history.py` は `generate` / `show_result` を使いません。

- チャットは、会話を独自に `st.session_state["chat_messages"]` に保持します。
- 履歴ページは、メモリ上の `history` リストを読みます。ページを再読み込みすると消えますが、これは仕様です。

### このコードで使っているStreamlitの注意点

同じ実行の中では、ウィジェットを作った後にそのウィジェットの `session_state` の値を変更できません。生成結果をウィジェットに入れたいときは、次の手順にします。

1. テキストを `*_pending` という名前のキーに保存する
2. `st.rerun()` する
3. ウィジェットを作る**前に**、そのキーから値を取り出してウィジェットのキーに入れる

実例は `writer/tools/blog.py` の `blog_outline_pending` と、`writer/tools/chat.py` の `chat_pending` です。
