"""要約ツール：テキスト・ファイル・URLから要約する。"""

import io

import requests
import streamlit as st
from bs4 import BeautifulSoup
from pypdf import PdfReader

from writer import ui

KEY = "summarize"
NAME = "要約"

SYSTEM = """\
あなたは優秀なリサーチアシスタントです。
- 元の文章に書かれていない情報を付け足さず、要点を正確に抽出してください。
- 重要度の高い情報から順に並べてください。
"""

STYLES = {
    "箇条書き": "重要なポイントを箇条書きでまとめてください。",
    "3行要約": "全体をちょうど3行（3文）で要約してください。",
    "段落（文章）": "自然な文章の段落で要約してください。",
    "TL;DR＋詳細": "最初に1文の結論（TL;DR）、続けて見出し付きで詳細な要点をまとめてください。",
    "要点＋アクション": "「要点」「決定事項」「TODO・次のアクション（担当や期限があれば併記）」に分けてまとめてください。議事録やメールスレッド向け。",
    "Q&A形式": "読者が抱きそうな疑問とその答えの形式でまとめてください。",
}
MAX_CHARS = 200_000  # 長すぎる入力の上限


def _read_file(file) -> str:
    if file.name.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file.getvalue()))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    raw = file.getvalue()
    for enc in ("utf-8", "cp932", "shift_jis", "euc-jp"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="ignore")


@st.cache_data(ttl=600, show_spinner="ページを取得しています…")
def _fetch_url(url: str) -> str:
    res = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (personal writing assistant)"})
    res.raise_for_status()
    res.encoding = res.apparent_encoding
    soup = BeautifulSoup(res.text, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form", "noscript"]):
        tag.decompose()
    root = soup.find("article") or soup.find("main") or soup.body or soup
    title = soup.title.get_text(strip=True) if soup.title else ""
    lines = [line.strip() for line in root.get_text("\n").splitlines() if line.strip()]
    return (f"タイトル: {title}\n\n" if title else "") + "\n".join(lines)


def render() -> None:
    ui.page_header("📄 要約", "長い文章・ファイル・Webページの内容を、目的に合わせた形式で要約します。")

    source = st.radio("入力方法", ["テキストを貼り付け", "ファイルをアップロード", "URLから取得"], horizontal=True)
    text = ""
    if source == "テキストを貼り付け":
        text = st.text_area("要約したい文章 *", height=250)
    elif source == "ファイルをアップロード":
        file = st.file_uploader("ファイル（.txt / .md / .pdf / .csv）", type=["txt", "md", "pdf", "csv"])
        if file:
            try:
                text = _read_file(file)
                st.caption(f"読み込み完了：{len(text):,} 文字")
            except Exception as e:  # noqa: BLE001
                st.error(f"ファイルを読み込めませんでした: {e}")
    else:
        url = st.text_input("URL *", placeholder="https://example.com/article")
        if url:
            try:
                text = _fetch_url(url)
                with st.expander(f"取得した本文（{len(text):,} 文字）"):
                    st.text(text[:3000] + ("…" if len(text) > 3000 else ""))
            except Exception as e:  # noqa: BLE001
                st.error(f"ページを取得できませんでした: {e}")

    col1, col2 = st.columns(2)
    style = col1.selectbox("要約の形式", list(STYLES))
    length = col2.select_slider("要約の長さ", options=["ごく短く", "短め", "標準", "詳しめ"], value="標準")
    focus = st.text_input("特に注目してほしい観点（任意）", placeholder="例：コストに関する部分 / 初心者向けに")
    language = st.selectbox("出力言語", ["日本語", "英語", "元の文章と同じ言語"])

    if len(text) > MAX_CHARS:
        st.warning(f"入力が長すぎるため、先頭 {MAX_CHARS:,} 文字のみを要約します。")
        text = text[:MAX_CHARS]

    if st.button("要約する", type="primary", icon=":material/summarize:", disabled=not text.strip()):
        prompt = f"""次の文章を要約してください。

## 要約の条件
- 形式: {STYLES[style]}
- 長さ: {length}
- 注目する観点: {focus or '（指定なし）'}
- 出力言語: {language}

## 元の文章
\"\"\"
{text}
\"\"\"
"""
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=text.strip()[:40])

    ui.show_result(KEY, NAME, filename="summary.md")
