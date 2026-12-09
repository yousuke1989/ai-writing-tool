"""文章校正・推敲ツール。"""

import streamlit as st

from writer import ui

KEY = "proofread"
NAME = "校正・推敲"

SYSTEM = """\
あなたは経験豊富な校正者です。
- 文意や筆者の個性を損なわない範囲で修正してください。
- 出力は「## 修正後の文章」「## 主な修正点」の2部構成にしてください。
- 修正点は「修正前 → 修正後（理由）」の形式の表で示してください。
"""

LEVELS = {
    "誤字脱字・文法のみ": "誤字脱字、変換ミス、文法・助詞の誤り、表記ゆれだけを直し、言い回しは変えないでください。",
    "読みやすく整える": "上記に加えて、冗長な表現・重複・長すぎる文を整理し、読みやすくしてください。",
    "しっかり推敲する": "上記に加えて、論理の流れ・構成・説得力も改善してください。必要なら段落の入れ替えも可。",
}


def render() -> None:
    ui.page_header("✅ 校正・推敲", "誤字脱字・表記ゆれのチェックから、読みやすさの改善まで行います。")

    text = st.text_area("チェックしたい文章 *", height=280)
    level = st.radio("チェックの強さ", list(LEVELS), index=1, horizontal=True)
    col1, col2 = st.columns(2)
    style = col1.selectbox("文体の統一", ["変更しない", "です・ます調に統一", "だ・である調に統一"])
    purpose = col2.text_input("文章の用途（任意）", placeholder="例：社内報告書 / ブログ / 論文")

    if st.button("校正する", type="primary", icon=":material/spellcheck:", disabled=not text.strip()):
        prompt = f"""次の文章を校正してください。

## 条件
- チェック内容: {LEVELS[level]}
- 文体: {style}
- 用途: {purpose or '（指定なし）'}

## 文章
\"\"\"
{text}
\"\"\"
"""
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=text.strip()[:40])

    ui.show_result(KEY, NAME, filename="proofread.md")
