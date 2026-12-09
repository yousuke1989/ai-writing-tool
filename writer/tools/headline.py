"""タイトル・キャッチコピー生成ツール。"""

import streamlit as st

from writer import ui

KEY = "headline"
NAME = "タイトル・キャッチコピー"

SYSTEM = "あなたは数々のヒットを生んだコピーライターです。読み手の目を止め、クリックや行動につながる言葉を考えてください。"

KINDS = {
    "ブログ記事タイトル": "32文字前後。SEOを意識し、主要キーワードを前半に入れる。",
    "キャッチコピー": "短く印象に残る一文。",
    "メール件名": "開封したくなる30文字以内の件名。スパムっぽい表現は避ける。",
    "YouTube動画タイトル": "興味を引き、内容が想像できる40文字前後。",
    "商品・サービス名": "覚えやすく、特徴が伝わる名前。読み方も併記。",
    "見出し・小見出し": "記事内の見出しとして、内容が一目で分かるもの。",
}


def render() -> None:
    ui.page_header("💡 タイトル・キャッチコピー", "記事タイトル、メール件名、キャッチコピーなどの案をまとめて出します。")

    kind = st.selectbox("作りたいもの", list(KINDS))
    content = st.text_area("内容・特徴・伝えたいこと *", height=150,
                           placeholder="例：初心者向けに、Pythonで家計簿アプリを作る手順を解説する記事")
    col1, col2 = st.columns(2)
    keywords = col1.text_input("入れたいキーワード（任意）")
    target = col2.text_input("ターゲット（任意）", placeholder="例：20代の社会人")
    col3, col4 = st.columns(2)
    count = col3.slider("案の数", 3, 20, 10)
    with_reason = col4.checkbox("各案の狙いを添える", value=True)

    if st.button("案を出す", type="primary", icon=":material/lightbulb:", disabled=not content.strip()):
        prompt = f"""次の内容について「{kind}」の案を{count}個出してください。
切り口（数字・疑問形・ベネフィット・意外性・共感など）を変えてバリエーションを持たせ、番号付きリストで出力してください。
{'各案の後に（狙い：〜）として短く意図を添えてください。' if with_reason else '案だけを出力してください。'}
最後に「## おすすめ」としてベスト3とその理由を書いてください。

## 内容
{content}

## 条件
- ルール: {KINDS[kind]}
- キーワード: {keywords or '（指定なし）'}
- ターゲット: {target or '（指定なし）'}
"""
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=f"{kind}: {content.strip()[:30]}")

    ui.show_result(KEY, NAME, filename="headlines.md")
