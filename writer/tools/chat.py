"""自由に相談できるライティングアシスタント（チャット）。"""

import streamlit as st

from writer import ui

KEY = "chat"
NAME = "フリーチャット"

SYSTEM = """\
あなたは何でも相談できるライティングアシスタントです。
文章の作成・添削・アイデア出し・構成の相談などに、具体的かつ実用的に応えてください。
相手の意図が曖昧な場合は、まず簡潔に確認の質問をしてください。
"""

SAMPLES = [
    "退職の挨拶文を、お世話になった部署向けに書いて",
    "自己PR文を400字で添削してほしい",
    "ブログのネタを10個、テーマは『一人暮らしの節約』",
    "プレゼンの冒頭で使える掴みのフレーズを考えて",
]


def render() -> None:
    ui.page_header("💬 フリーチャット", "決まった形式にとらわれず、文章についてなんでも相談できます。")

    messages = st.session_state.setdefault("chat_messages", [])

    if messages:
        if st.button("会話をリセット", icon=":material/restart_alt:"):
            st.session_state["chat_messages"] = []
            st.rerun()
    else:
        st.markdown("**例えばこんな使い方：**")
        cols = st.columns(2)
        for i, sample in enumerate(SAMPLES):
            if cols[i % 2].button(sample, key=f"chat_sample_{i}", width="stretch"):
                st.session_state["chat_pending"] = sample
                st.rerun()

    for m in messages:
        with st.chat_message("user" if m["role"] == "user" else "assistant"):
            st.markdown(m["text"])

    user_input = st.chat_input("メッセージを入力…") or st.session_state.pop("chat_pending", None)
    if user_input:
        with st.chat_message("user"):
            st.markdown(user_input)
        new_messages = [*messages, {"role": "user", "text": user_input}]
        with st.chat_message("assistant"):
            reply = ui.stream_to_screen(new_messages, SYSTEM)
        if reply:
            new_messages.append({"role": "model", "text": reply})
            st.session_state["chat_messages"] = new_messages
            ui.add_history(NAME, user_input[:40], reply)
            st.rerun()
