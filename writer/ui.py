"""各ツールで共通して使うUI部品（生成・結果表示・修正・履歴）。"""

from dataclasses import dataclass
from datetime import datetime

import streamlit as st

from writer import llm


@dataclass
class Settings:
    api_key: str
    model: str
    temperature: float
    user_instruction: str


def get_settings() -> Settings:
    return st.session_state["settings"]


def _state_key(tool_key: str, name: str) -> str:
    return f"{tool_key}__{name}"


def add_history(tool_name: str, title: str, text: str) -> None:
    st.session_state.setdefault("history", []).insert(
        0,
        {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "tool": tool_name,
            "title": title,
            "text": text,
        },
    )


def stream_to_screen(messages: list[llm.Message], system: str | None) -> str | None:
    """Geminiの出力を画面にストリーミング表示し、完成したテキストを返す。"""
    s = get_settings()
    if not s.api_key:
        st.error("サイドバーで Gemini APIキーを設定してください。")
        return None

    placeholder = st.empty()
    try:
        with placeholder.container(border=True):
            text = st.write_stream(
                llm.stream_text(
                    api_key=s.api_key,
                    model=s.model,
                    messages=messages,
                    system_instruction=llm.build_system_instruction(system, s.user_instruction),
                    temperature=s.temperature,
                )
            )
    except Exception as e:  # noqa: BLE001 - 画面にエラーを表示するため広く捕捉
        placeholder.empty()
        st.error(llm.describe_error(e))
        return None
    placeholder.empty()

    if not isinstance(text, str) or not text.strip():
        st.warning("出力が空でした。入力内容やモデルを変えて再実行してください。")
        return None
    return text


def generate(
    tool_key: str,
    tool_name: str,
    prompt: str,
    *,
    system: str | None = None,
    title: str = "",
) -> str | None:
    """新しく生成し、結果と会話をセッションに保存する。"""
    messages: list[llm.Message] = [{"role": "user", "text": prompt}]
    text = stream_to_screen(messages, system)
    if text is None:
        return None
    messages.append({"role": "model", "text": text})
    st.session_state[_state_key(tool_key, "conv")] = messages
    st.session_state[_state_key(tool_key, "system")] = system
    st.session_state[_state_key(tool_key, "result")] = text
    add_history(tool_name, title or prompt[:40], text)
    return text


def show_result(tool_key: str, tool_name: str, *, filename: str = "output.md") -> None:
    """保存された生成結果を表示し、コピー・ダウンロード・追加修正を提供する。"""
    text = st.session_state.get(_state_key(tool_key, "result"))
    if not text:
        return

    st.divider()
    header_col, count_col = st.columns([3, 1])
    header_col.subheader("生成結果")
    count_col.caption(f"{len(text):,} 文字")

    preview_tab, copy_tab = st.tabs(["プレビュー", "コピー用テキスト"])
    with preview_tab:
        st.markdown(text)
    with copy_tab:
        st.caption("右上のアイコンでクリップボードにコピーできます。")
        st.code(text, language=None, wrap_lines=True)

    btn_col1, btn_col2 = st.columns(2)
    btn_col1.download_button(
        "ダウンロード (.md)",
        data=text.encode("utf-8"),
        file_name=filename,
        mime="text/markdown",
        icon=":material/download:",
        width="stretch",
        key=_state_key(tool_key, "download"),
    )
    if btn_col2.button(
        "結果をクリア", icon=":material/delete:", width="stretch",
        key=_state_key(tool_key, "clear"),
    ):
        for name in ("result", "conv", "system"):
            st.session_state.pop(_state_key(tool_key, name), None)
        st.rerun()

    with st.form(_state_key(tool_key, "refine_form"), clear_on_submit=True):
        instruction = st.text_input(
            "この結果をさらに修正する",
            placeholder="例：もっと短く / 敬語をやわらかく / 具体例を追加して / 見出しを5つに",
        )
        submitted = st.form_submit_button("修正して再生成", icon=":material/auto_fix_high:")

    if submitted and instruction.strip():
        conv: list[llm.Message] = list(st.session_state.get(_state_key(tool_key, "conv"), []))
        conv.append(
            {
                "role": "user",
                "text": f"直前の出力を次の指示に従って修正し、修正後の全文だけを出力してください。\n\n指示: {instruction}",
            }
        )
        new_text = stream_to_screen(conv, st.session_state.get(_state_key(tool_key, "system")))
        if new_text:
            conv.append({"role": "model", "text": new_text})
            st.session_state[_state_key(tool_key, "conv")] = conv
            st.session_state[_state_key(tool_key, "result")] = new_text
            add_history(tool_name, f"(修正) {instruction[:30]}", new_text)
            st.rerun()


def page_header(title: str, description: str) -> None:
    st.title(title)
    st.caption(description)
