"""SNS投稿作成ツール。"""

import streamlit as st

from writer import ui

KEY = "sns"
NAME = "SNS投稿作成"

SYSTEM = "あなたはSNSマーケティングに強いコピーライターです。各プラットフォームの文化と文字数制限に合った、反応を得やすい投稿を作成してください。"

PLATFORMS = {
    "X（旧Twitter）": "全角140文字以内。冒頭1行で興味を引く。",
    "X（長文ポスト・スレッド）": "1投稿140文字以内で、3〜6投稿のスレッド形式。各投稿に番号（1/）を付ける。",
    "Instagram": "キャプションとして改行を多用し読みやすく。最後にハッシュタグを10〜15個。",
    "Threads": "500文字以内。会話的で親しみやすく。",
    "Facebook": "ストーリー性を持たせ、やや長めでも可。",
    "LinkedIn": "プロフェッショナルなトーン。学び・知見を共有する形。英語圏向けでなければ日本語で。",
    "note・ブログの告知": "記事の要点を3つほど示し、続きを読みたくなる告知文。",
}


def render() -> None:
    ui.page_header("📣 SNS投稿作成", "テーマや伝えたいことから、プラットフォームに合わせた投稿文を作ります。")

    topic = st.text_area("投稿したい内容・テーマ *", height=150,
                         placeholder="例：新しいブログ記事「在宅ワークで集中力を保つ5つの方法」を公開した")
    col1, col2 = st.columns(2)
    platform = col1.selectbox("プラットフォーム", list(PLATFORMS))
    count = col2.number_input("案の数", min_value=1, max_value=5, value=3)
    col3, col4 = st.columns(2)
    tone = col3.selectbox("トーン", ["親しみやすい", "専門的・信頼感", "ユーモアあり", "熱量高め", "落ち着いた"])
    goal = col4.selectbox("目的", ["共感・いいねを集める", "記事・サイトへ誘導", "商品・サービスの宣伝", "お知らせ・告知", "フォロワーとの交流"])
    col5, col6 = st.columns(2)
    hashtags = col5.checkbox("ハッシュタグを付ける", value=True)
    emoji = col6.checkbox("絵文字を使う", value=True)
    url = st.text_input("リンクURL（任意）")

    if st.button("投稿文を作成", type="primary", icon=":material/campaign:", disabled=not topic.strip()):
        prompt = f"""次の内容で{platform}向けの投稿文を{count}案作成してください。各案は「### 案1」のように見出しで区切ってください。

## 内容
{topic}

## 条件
- プラットフォームのルール: {PLATFORMS[platform]}
- トーン: {tone}
- 目的: {goal}
- ハッシュタグ: {'付ける' if hashtags else '付けない'}
- 絵文字: {'適度に使う' if emoji else '使わない'}
- リンクURL: {url or '（なし）'}
"""
        ui.generate(KEY, NAME, prompt, system=SYSTEM, title=f"{platform}: {topic.strip()[:30]}")

    ui.show_result(KEY, NAME, filename="sns_posts.md")
