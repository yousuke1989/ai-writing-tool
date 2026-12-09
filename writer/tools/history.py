"""生成履歴ページ（ブラウザのセッション中のみ保持）。"""

import streamlit as st

from writer import ui


def render() -> None:
    ui.page_header("🕘 生成履歴", "このセッション中に生成した結果の一覧です。ページを再読み込みすると消えるので、必要なものはダウンロードしてください。")

    history = st.session_state.get("history", [])
    if not history:
        st.info("まだ生成履歴はありません。")
        return

    tools = sorted({h["tool"] for h in history})
    selected = st.multiselect("ツールで絞り込み", tools, default=tools)
    keyword = st.text_input("キーワード検索", placeholder="本文やタイトルに含まれる語句")
    items = [
        h for h in history
        if h["tool"] in selected and (not keyword or keyword in h["text"] or keyword in h["title"])
    ]

    all_md = "\n\n---\n\n".join(f"# [{h['tool']}] {h['title']}\n_{h['time']}_\n\n{h['text']}" for h in items)
    col1, col2 = st.columns(2)
    col1.download_button("表示中の履歴をまとめてダウンロード", all_md.encode("utf-8"), "history.md",
                         "text/markdown", icon=":material/download:", width="stretch", disabled=not items)
    if col2.button("履歴をすべて削除", icon=":material/delete_forever:", width="stretch"):
        st.session_state["history"] = []
        st.rerun()

    st.caption(f"{len(items)} 件")
    for i, h in enumerate(items):
        with st.expander(f"{h['time']}｜{h['tool']}｜{h['title']}"):
            st.markdown(h["text"])
            st.code(h["text"], language=None, wrap_lines=True)
            st.download_button("ダウンロード", h["text"].encode("utf-8"), f"history_{i + 1}.md",
                               "text/markdown", key=f"hist_dl_{i}", icon=":material/download:")
