"""メール返信作成ツール。"""

import streamlit as st

from writer import ui

KEY = "email"
NAME = "メール返信作成"

SYSTEM = """\
あなたはビジネスコミュニケーションに精通した秘書です。
- 受信メールの内容と相手との関係性を踏まえ、そのまま送れる返信メールを作成してください。
- 不明な日時・金額などは捏造せず【 】で埋める箇所として残してください（例：【日時】）。
- 各案は「件名」「本文」の順で出力してください。
"""

INTENTS = ["おまかせ（内容に合わせて）", "承諾する・引き受ける", "丁寧にお断りする", "お礼を伝える",
           "日程を調整する", "質問・確認をする", "謝罪する", "催促する・リマインドする"]
RELATIONS = ["取引先・社外", "顧客", "上司・目上の人", "同僚", "部下・後輩", "友人・知人"]
POLITENESS = ["フランク", "ややカジュアル", "標準的なビジネス", "丁寧", "最上級に丁寧"]


def render() -> None:
    ui.page_header("✉️ メール返信作成", "受け取ったメールを貼り付けると、状況に合った返信文を作成します。")

    received = st.text_area("受信したメール本文 *", height=200,
                            placeholder="返信したいメールをここに貼り付けてください。")
    col1, col2 = st.columns(2)
    intent = col1.selectbox("返信の方向性", INTENTS)
    relation = col2.selectbox("相手との関係", RELATIONS)
    politeness = st.select_slider("丁寧さ", options=POLITENESS, value="標準的なビジネス")
    points = st.text_area("返信に含めたい要点（任意）", height=100,
                          placeholder="例：来週火曜の14時なら対応可能。資料は金曜までに送る。")
    col3, col4 = st.columns(2)
    sender = col3.text_input("自分の名前・署名（任意）", placeholder="例：山田 太郎")
    variations = col4.number_input("作成する案の数", min_value=1, max_value=3, value=1)
    length = st.radio("長さ", ["簡潔に", "標準", "詳しく"], index=1, horizontal=True)

    if st.button("返信文を作成", type="primary", icon=":material/reply:", disabled=not received.strip()):
        prompt = f"""次のメールへの返信を{variations}案作成してください。

## 受信メール
{received}

## 条件
- 返信の方向性: {intent}
- 相手との関係: {relation}
- 丁寧さ: {politeness}
- 長さ: {length}
- 含めたい要点: {points or '（特になし。受信内容から適切に判断）'}
- 差出人の署名: {sender or '（未指定。末尾は【署名】としておく）'}
"""
        if variations > 1:
            prompt += "\n各案は「### 案1」のように見出しで区切り、トーンや構成に違いを持たせてください。"
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=received.strip()[:40])

    ui.show_result(KEY, NAME, filename="email_reply.md")
