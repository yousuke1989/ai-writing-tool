"""翻訳ツール。"""

import streamlit as st

from writer import ui

KEY = "translate"
NAME = "翻訳"

SYSTEM = "あなたはプロの翻訳者です。原文の意図・ニュアンス・専門用語を正確に保ちつつ、訳文として自然な文章にしてください。"

LANGUAGES = ["英語", "日本語", "中国語（簡体字）", "中国語（繁体字）", "韓国語", "スペイン語", "フランス語", "ドイツ語",
             "ポルトガル語", "イタリア語", "ベトナム語", "タイ語", "インドネシア語"]
STYLES = ["自然な意訳", "原文に忠実な直訳寄り", "ビジネス文書向け", "カジュアルな会話向け", "技術文書向け"]


def render() -> None:
    ui.page_header("🌐 翻訳", "ニュアンスを保った自然な翻訳。用語の解説や逆翻訳でのチェックもできます。")

    text = st.text_area("翻訳したい文章 *", height=250)
    col1, col2 = st.columns(2)
    target = col1.selectbox("翻訳先の言語", LANGUAGES)
    style = col2.selectbox("訳し方", STYLES)
    glossary = st.text_area("用語の指定（任意）", height=70, placeholder="例：顧客 → client, 案件 → project")
    col3, col4 = st.columns(2)
    explain = col3.checkbox("訳のポイント・注意点を解説する")
    back = col4.checkbox("確認用に逆翻訳（日本語）を付ける")

    if st.button("翻訳する", type="primary", icon=":material/translate:", disabled=not text.strip()):
        extras = []
        if explain:
            extras.append("訳文の後に「## 訳のポイント」として、訳し分けや注意点を日本語で簡潔に解説する")
        if back:
            extras.append("最後に「## 逆翻訳（確認用）」として訳文を日本語に訳し戻したものを付ける")
        prompt = f"""次の文章を{target}に翻訳してください。

## 条件
- 訳し方: {style}
- 用語の指定: {glossary or '（なし）'}
- 出力: まず「## 翻訳」として訳文。{' / '.join(extras) if extras else '訳文のみを出力する'}

## 原文
\"\"\"
{text}
\"\"\"
"""
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=f"→{target}: {text.strip()[:30]}")

    ui.show_result(KEY, NAME, filename="translation.md")
