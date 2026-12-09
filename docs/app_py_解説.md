# `app.py` の解説

`app.py` はアプリの**入り口**になるファイルです。`start.bat` をダブルクリックすると、最初にこのファイルが読み込まれます。

このファイルが担当しているのは、次の4つです。

1. 画面全体の設定（タブのタイトルなど）
2. 左側の**サイドバー**（APIキー、モデル、創造性、共通の追加指示）
3. **ホーム画面**（ツールの一覧）
4. 左メニューの**ページ切り替え**

ブログ作成やメール返信など、各ツールの中身はここには書かれていません。`writer/tools/` フォルダにあります（後半の「どこを直せばいい？」を参照）。

---

## 全体の流れ

ブラウザでボタンを押したり文字を入力したりするたびに、Streamlit は `app.py` を**上から下まで毎回読み直して**画面を作り直します。読み込まれる順番は次のとおりです。

```
① 部品の読み込み（import）
② .env からAPIキーを読む
③ 画面全体の設定
④ 関数の準備（まだ実行はしない）
⑤ サイドバーを表示する          ← 88行目
⑥ ページの一覧を作る            ← 90〜91行目
⑦ 左メニューを作り、選ばれたページを表示する  ← 93〜99行目
```

---

## 1〜18行目：準備

```python
import os
import unicodedata

import streamlit as st
from dotenv import load_dotenv

from writer import llm
from writer.tools import TOOLS
from writer.ui import Settings
```

**import** は、ほかのファイルやライブラリの機能を使えるようにする命令です。

| 読み込むもの | 役割 |
|---|---|
| `os` | パソコンの環境変数（`.env` の中身など）を読むため |
| `unicodedata` | 全角文字を半角に変換するため |
| `streamlit as st` | 画面を作るライブラリ。以降は `st.〜` と短く書けます |
| `load_dotenv` | `.env` ファイルを読み込むため |
| `llm` | Gemini とやり取りする自作のファイル（`writer/llm.py`） |
| `TOOLS` | ツールの一覧（`writer/tools/__init__.py`） |
| `Settings` | サイドバーの設定をひとまとめにする入れ物（`writer/ui.py`） |

```python
load_dotenv()
```
`.env` ファイルの中身（`GEMINI_API_KEY=...`）を読み込みます。

```python
st.set_page_config(page_title="AIライティングツール", page_icon="✍️", layout="wide")
```
ブラウザのタブに表示される**タイトルとアイコン**、画面を**横に広く使う**設定です。

> 💡 **変えたいとき**：タブの名前を変えたいなら `page_title="..."` の中身を書き換えます。

---

## 21〜28行目：APIキーの最初の値を探す（`_initial_api_key`）

```python
def _initial_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    if not key:
        try:
            key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            key = ""
    return key
```

`def` は**関数**（ひとまとまりの処理）を作る命令です。この関数は、APIキーを次の順番で探します。

1. `.env` の `GEMINI_API_KEY`
2. `.env` の `GOOGLE_API_KEY`
3. `.streamlit/secrets.toml` の `GEMINI_API_KEY`
4. どれもなければ空っぽ（`""`）

見つかったキーは、サイドバーのAPIキー欄に最初から入った状態になります。

---

## 31〜39行目：入力されたAPIキーを整える（`_normalize_api_key`）

```python
def _normalize_api_key(raw: str) -> tuple[str, str | None]:
    key = "".join(unicodedata.normalize("NFKC", raw or "").split())
    if key.isascii():
        return key, None
    return "", ("APIキーに日本語などの使えない文字が含まれています。...")
```

以前「ASCII コーデック」エラーが出たときに追加した部分です。

- `unicodedata.normalize("NFKC", ...)`：全角の英数字（`ＡＩｚａ`）を半角（`AIza`）に変換します
- `.split()` と `"".join(...)`：空白や改行をすべて取り除きます
- `key.isascii()`：半角の英数字と記号だけかどうかを確認します

戻り値は「**整えたキー**」と「**エラー文**」の2つです。

| 状況 | 整えたキー | エラー文 |
|---|---|---|
| 問題なし | `AIza...` | なし（`None`） |
| 日本語が混ざっている | 空っぽ | 「APIキーに日本語などの…」 |

---

## 42〜71行目：サイドバー（`render_sidebar`）

画面左の「⚙️ 設定」部分を作ります。

```python
with st.sidebar:
```
この下に字下げして書いたものは、すべて**サイドバーの中**に表示されます。

### APIキー欄（45〜55行目）

```python
if "api_key_input" not in st.session_state:
    st.session_state["api_key_input"] = _initial_api_key()
api_key = st.text_input("Gemini APIキー", type="password", key="api_key_input", ...)
```

- `st.session_state` は、**ページを再読み込みするまで値を覚えておく場所**です。初回だけ、`.env` から見つけたキーを入れておきます。
- `st.text_input` は1行の入力欄です。`type="password"` にすると、入力内容が `●●●` で隠れます。

```python
api_key, key_error = _normalize_api_key(api_key)
if key_error:
    st.error(key_error)        # 赤いエラー表示
elif not api_key:
    st.warning("APIキーを入力してください。...")  # 黄色い注意表示
```
入力されたキーを整え、問題があれば赤字、未入力なら黄色で知らせます。

### モデル選択（57〜59行目）

```python
models = llm.list_models(api_key) if api_key else llm.FALLBACK_MODELS
model = st.selectbox("モデル", models, index=llm.pick_default_model(models), ...)
```

- APIキーがあれば、Gemini に「使えるモデルの一覧」を問い合わせます。
- キーがなければ、`writer/llm.py` に書いてある予備の一覧（`FALLBACK_MODELS`）を使います。
- `st.selectbox` はプルダウンメニューです。`index=` で最初に選ばれている項目を決めます（最新の flash モデル）。

### 創造性（60〜61行目）

```python
temperature = st.slider("創造性（temperature）", 0.0, 2.0, 0.8, 0.1, ...)
```
スライダーです。数字は順に **最小値 0.0、最大値 2.0、初期値 0.8、刻み 0.1** です。

> 💡 **変えたいとき**：初期値を変えたいなら `0.8` を書き換えます（例：`0.5` にすると、より堅実な文章が出やすくなります）。

### 共通の追加指示（62〜67行目）

```python
with st.expander("共通の追加指示（全ツールに適用）"):
    user_instruction = st.text_area("文体の好みなど", ...)
```
`st.expander` は、クリックで開閉できる折りたたみ欄です。中に複数行の入力欄（`st.text_area`）があります。ここに書いた内容は、すべてのツールでAIへの指示に追加されます。

### 設定をまとめて保存（69〜71行目）

```python
st.session_state["settings"] = Settings(
    api_key=api_key, model=model, temperature=temperature, user_instruction=user_instruction,
)
```
サイドバーで決めた4つの値をひとまとめにして保存します。各ツールはここから設定を取り出して Gemini を呼び出します。

> ⚠️ サイドバーに新しい設定を増やしたいときは、ここと `writer/ui.py` の `Settings` の両方に項目を追加する必要があります。

---

## 74〜85行目：ホーム画面（`home`）

```python
def home() -> None:
    st.title("✍️ AIライティングツール")
    st.caption("書く・整える・相談する。...")

    for group in ("書く", "整える", "その他"):
        st.subheader(group)
        tools = [t for t in TOOLS if t.group == group]
        cols = st.columns(2)
        for i, tool in enumerate(tools):
            with cols[i % 2].container(border=True):
                st.page_link(pages[tool.url_path], label=f"**{tool.title}**", icon=tool.icon)
                st.caption(tool.description)
```

| 部分 | 意味 |
|---|---|
| `st.title` | いちばん大きな見出し |
| `st.caption` | 小さな灰色の説明文 |
| `for group in (...)` | 「書く」「整える」「その他」の順に、同じ処理をくり返す |
| `st.subheader` | グループ名の見出し |
| `st.columns(2)` | 画面を左右2列に分ける |
| `cols[i % 2]` | ツールを左・右・左・右…と交互に並べる |
| `container(border=True)` | 枠線つきの箱（カード）を作る |
| `st.page_link` | クリックするとそのツールのページへ移動するリンク |

> 💡 **変えたいとき**：ホーム画面の見出しや説明文は `st.title(...)` と `st.caption(...)` の中を書き換えます。3列にしたいなら `st.columns(3)` と `cols[i % 3]` に変えます。

---

## 88〜99行目：実際に画面を作る部分

ここまでは関数を「準備」しただけです。実際に動くのはここからです。

```python
render_sidebar()
```
① サイドバーを表示します。

```python
pages = {t.url_path: st.Page(t.render, title=t.title, icon=t.icon, url_path=t.url_path) for t in TOOLS}
home_page = st.Page(home, title="ホーム", icon=":material/home:", default=True)
```
② ツール一覧（`TOOLS`）から、ツールごとにページを1つずつ作ります。`default=True` は「最初に開くページはホーム」という意味です。

```python
nav = st.navigation({
    "": [home_page],
    "書く": [...],
    "整える": [...],
    "その他": [...],
})
nav.run()
```
③ 左メニューを「書く／整える／その他」のグループに分けて作ります。`nav.run()` で、いま選ばれているページを表示します。

---

## どこを直せばいい？（目的別）

| やりたいこと | 直す場所 |
|---|---|
| ブラウザのタブ名・アイコンを変える | `app.py` 18行目 `st.set_page_config` |
| ホーム画面の見出し・説明文を変える | `app.py` 75〜76行目 |
| 創造性の初期値を変える | `app.py` 60行目の `0.8` |
| サイドバーの文言を変える | `app.py` 44〜67行目の `"..."` の中 |
| ツールの名前・説明・並び順・グループを変える | `writer/tools/__init__.py` の `TOOLS` |
| 各ツールの入力欄やAIへの指示を変える | `writer/tools/ツール名.py`（例：`blog.py`、`email_reply.py`） |
| 結果の表示・コピー・修正ボタンを変える | `writer/ui.py` の `show_result` |
| モデルの選ばれ方・AIへの共通指示を変える | `writer/llm.py` |
| 新しいツールを追加する | `writer/tools/` に新しいファイルを作り、`TOOLS` に1行追加 |

---

## 修正するときの注意

- **字下げ（先頭の空白）に意味があります。** Python では、行頭の空白の数で「どこまでが同じまとまりか」を決めています。字下げをずらすとエラーになります。
- **`"` や `(` `)` の対応を崩さないでください。** 文字を書き換えるときは、`"` と `"` の**内側だけ**を変えると安全です。
- **修正後の確認方法**：ファイルを保存してから、ブラウザで **F5キー** を押して再読み込みします。画面に赤いエラーが出たら、直前の修正を元に戻してください。
- 直したい内容を日本語で伝えてもらえれば、こちらで修正することもできます。
