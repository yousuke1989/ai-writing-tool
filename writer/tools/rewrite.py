"""リライト・言い換えツール。"""

import streamlit as st

from writer import ui

KEY = "rewrite"
NAME = "リライト・言い換え"

SYSTEM = "あなたは文章表現のプロです。元の文章の意味と情報を保ったまま、指定された条件で書き直してください。"

TONES = ["ビジネス（丁寧）", "やわらかく親しみやすく", "カジュアル", "フォーマル・格式高く",
         "やさしい日本語（子どもや外国人にも分かる）", "説得力を高める", "熱量高く・エモーショナルに", "簡潔・事務的に"]
LENGTHS = ["大幅に短く（半分程度）", "少し短く", "同じくらい", "少し長く", "大幅に長く（2倍程度）"]


def render() -> None:
    ui.page_header("🔄 リライト・言い換え", "文章のトーンや長さ、対象読者を変えて書き直します。")

    text = st.text_area("元の文章 *", height=250)
    col1, col2 = st.columns(2)
    tone = col1.selectbox("トーン", TONES)
    length = col2.select_slider("長さ", options=LENGTHS, value="同じくらい")
    reader = st.text_input("対象読者（任意）", placeholder="例：ITに詳しくない高齢の方")
    variations = st.number_input("作成するパターン数", min_value=1, max_value=5, value=1)

    if st.button("リライトする", type="primary", icon=":material/autorenew:", disabled=not text.strip()):
        prompt = f"""次の文章を書き直してください。

## 条件
- トーン: {tone}
- 長さ: {length}
- 対象読者: {reader or '（指定なし）'}
- パターン数: {variations}（2つ以上の場合は「### パターン1」のように見出しで区切る）

## 元の文章
\"\"\"
{text}
\"\"\"
"""
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=text.strip()[:40])

    ui.show_result(KEY, NAME, filename="rewrite.md")
