"""AIライティングツール（個人用） - エントリーポイント

起動:  streamlit run app.py
"""

import os
import unicodedata

import streamlit as st
from dotenv import load_dotenv

from writer import llm
from writer.tools import TOOLS
from writer.ui import Settings

load_dotenv()

st.set_page_config(page_title="AIライティングツール", page_icon="✍️", layout="wide")


def _initial_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    if not key:
        try:
            key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:  # secrets.toml が無い場合
            key = ""
    return key


def _normalize_api_key(raw: str) -> tuple[str, str | None]:
    """全角→半角に変換し、空白を除去する。APIキーとして使えない文字があればエラー文を返す。"""
    key = "".join(unicodedata.normalize("NFKC", raw or "").split())
    if key.isascii():
        return key, None
    return "", (
        "APIキーに日本語などの使えない文字が含まれています。"
        "入力欄を空にしてから、Google AI Studio でコピーしたキー（AIza から始まる英数字）だけを貼り付けてください。"
    )


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("### ⚙️ 設定")
        if "api_key_input" not in st.session_state:
            st.session_state["api_key_input"] = _initial_api_key()
        api_key = st.text_input(
            "Gemini APIキー", type="password", key="api_key_input",
            help="`.env` に GEMINI_API_KEY を書いておくと自動で読み込まれます。",
        )
        api_key, key_error = _normalize_api_key(api_key)
        if key_error:
            st.error(key_error)
        elif not api_key:
            st.warning("APIキーを入力してください。[Google AI Studio](https://aistudio.google.com/apikey) で無料で取得できます。")

        models = llm.list_models(api_key) if api_key else llm.FALLBACK_MODELS
        model = st.selectbox("モデル", models, index=llm.pick_default_model(models),
                             help="flash: 高速・安価 / pro: 高品質")
        temperature = st.slider("創造性（temperature）", 0.0, 2.0, 0.8, 0.1,
                                help="低いほど堅実で安定、高いほど自由で多様な表現になります。")
        with st.expander("共通の追加指示（全ツールに適用）"):
            user_instruction = st.text_area(
                "文体の好みなど", key="user_instruction", height=120,
                placeholder="例：一文を短めに。専門用語には簡単な説明を添える。「〜と思います」を多用しない。",
                label_visibility="collapsed",
            )

    st.session_state["settings"] = Settings(
        api_key=api_key, model=model, temperature=temperature, user_instruction=user_instruction,
    )


def home() -> None:
    st.title("✍️ AIライティングツール")
    st.caption("書く・整える・相談する。文章まわりの作業をひとまとめにした個人用AIアシスタントです。")

    for group in ("書く", "整える", "その他"):
        st.subheader(group)
        tools = [t for t in TOOLS if t.group == group]
        cols = st.columns(2)
        for i, tool in enumerate(tools):
            with cols[i % 2].container(border=True):
                st.page_link(pages[tool.url_path], label=f"**{tool.title}**", icon=tool.icon)
                st.caption(tool.description)


render_sidebar()

pages = {t.url_path: st.Page(t.render, title=t.title, icon=t.icon, url_path=t.url_path) for t in TOOLS}
home_page = st.Page(home, title="ホーム", icon=":material/home:", default=True)

nav = st.navigation({
    "": [home_page],
    "書く": [pages[t.url_path] for t in TOOLS if t.group == "書く"],
    "整える": [pages[t.url_path] for t in TOOLS if t.group == "整える"],
    "その他": [pages[t.url_path] for t in TOOLS if t.group == "その他"],
})
nav.run()
