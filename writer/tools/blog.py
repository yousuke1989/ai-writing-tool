"""ブログ記事作成ツール：構成案 → 本文 の2ステップで執筆する。"""

import streamlit as st

from writer import ui

KEY = "blog"
NAME = "ブログ記事作成"

SYSTEM = """\
あなたはSEOとWebライティングに強いブログ編集者です。
- 読者の検索意図を満たし、具体例や手順を交えた、読み応えのある記事を書いてください。
- 見出しはMarkdownの ## / ### を使ってください。
- 事実が不確かな数値・固有名詞は断定せず、必要なら「※要確認」と注記してください。
"""

PURPOSES = ["情報提供・解説", "ハウツー・手順", "比較・ランキング", "レビュー・体験談", "コラム・意見"]
TONES = ["親しみやすい（です・ます）", "丁寧で専門的（です・ます）", "簡潔で論理的（だ・である）", "カジュアル・話し言葉"]


def _brief(theme, keywords, reader, purpose, tone, length, extras) -> str:
    lines = [
        f"- テーマ: {theme}",
        f"- 含めたいキーワード: {keywords or '（指定なし）'}",
        f"- 想定読者: {reader or '（指定なし）'}",
        f"- 記事の種類: {purpose}",
        f"- 文体: {tone}",
        f"- 目標文字数: 約{length}文字",
    ]
    if extras:
        lines.append(f"- 追加要素: {', '.join(extras)}")
    return "\n".join(lines)


def render() -> None:
    ui.page_header("📝 ブログ記事作成", "テーマを入力して、構成案づくりから本文の執筆まで行います。")

    # 構成案を生成した直後は、ウィジェット生成前に値を反映する
    if pending := st.session_state.pop("blog_outline_pending", None):
        st.session_state["blog_outline"] = pending

    theme = st.text_input("記事のテーマ・タイトル案 *", placeholder="例：在宅ワークで集中力を保つ方法")
    col1, col2 = st.columns(2)
    keywords = col1.text_input("キーワード（カンマ区切り）", placeholder="例：在宅ワーク, 集中力, 習慣")
    reader = col2.text_input("想定読者", placeholder="例：在宅勤務を始めたばかりの会社員")
    col3, col4 = st.columns(2)
    purpose = col3.selectbox("記事の種類", PURPOSES)
    tone = col4.selectbox("文体", TONES)
    length = st.select_slider("目標文字数", options=[1000, 2000, 3000, 4000, 5000, 7000, 10000], value=3000)
    extras = st.multiselect(
        "追加要素",
        ["導入で読者の悩みに共感", "まとめ", "よくある質問（FAQ）", "メタディスクリプション（120字）", "表を使った比較", "行動を促す締め（CTA）"],
        default=["導入で読者の悩みに共感", "まとめ"],
    )
    memo = st.text_area("盛り込みたい内容・自分の体験メモ（任意）", height=100,
                        placeholder="例：自分はポモドーロで25分集中→5分休憩をしている。朝の散歩が効果的だった。")

    brief = _brief(theme, keywords, reader, purpose, tone, length, extras)
    if memo.strip():
        brief += f"\n- 盛り込みたい内容・体験メモ:\n{memo}"

    st.markdown("#### ステップ1：構成案（任意）")
    if st.button("構成案を作成", icon=":material/list_alt:", disabled=not theme):
        outline = ui.stream_to_screen(
            [{"role": "user", "text": (
                "次の条件でブログ記事の構成案を作成してください。\n"
                "タイトル案を3つ、続けて見出し（##, ###）ごとに書く内容を1行で添えた構成を出力してください。\n\n"
                + brief
            )}],
            SYSTEM,
        )
        if outline:
            st.session_state["blog_outline_pending"] = outline
            st.rerun()

    outline = st.text_area(
        "構成案（自由に編集できます。空欄なら構成もAIにおまかせ）",
        key="blog_outline",
        height=250,
    )

    st.markdown("#### ステップ2：本文の執筆")
    if st.button("記事を執筆する", type="primary", icon=":material/edit:", disabled=not theme):
        prompt = "次の条件でブログ記事の本文を書いてください。\n\n" + brief
        if outline.strip():
            prompt += f"\n\n## 構成（この構成に沿って執筆すること）\n{outline}"
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=theme)

    ui.show_result(KEY, NAME, filename="blog_article.md")
