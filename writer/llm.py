"""Gemini API との通信をまとめたモジュール。"""

import re
from collections.abc import Iterator
from typing import TypedDict

import streamlit as st
from google import genai
from google.genai import errors, types

# APIからモデル一覧を取得できなかった場合のフォールバック
FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-flash-latest"]

# テキスト生成に向かないモデルを一覧から除外するためのキーワード
_EXCLUDE_KEYWORDS = ("tts", "image", "audio", "live", "embedding", "robotics", "computer-use", "veo", "imagen")

BASE_SYSTEM_INSTRUCTION = """\
あなたは日本語に精通したプロのライター兼編集者です。
- 指示がない限り、自然で読みやすい日本語で出力してください。
- 出力はMarkdownで整形してください。
- 前置き（「承知しました」「以下が〜です」など）や後書きは書かず、成果物だけを出力してください。
"""


class Message(TypedDict):
    role: str  # "user" or "model"
    text: str


@st.cache_resource(show_spinner=False)
def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


@st.cache_data(ttl=3600, show_spinner=False)
def list_models(api_key: str) -> list[str]:
    """generateContent に対応した Gemini モデル名の一覧を返す。"""
    try:
        names = []
        for m in get_client(api_key).models.list():
            name = (m.name or "").removeprefix("models/")
            actions = m.supported_actions or []
            if (
                "generateContent" in actions
                and name.startswith("gemini")
                and not any(k in name for k in _EXCLUDE_KEYWORDS)
            ):
                names.append(name)
        return sorted(set(names), key=_version_sort_key) or FALLBACK_MODELS
    except Exception:
        return FALLBACK_MODELS


def _version(name: str) -> tuple[int, ...]:
    """'gemini-3.8-flash' → (3, 8)。バージョン番号が無い名前は ()。"""
    match = re.match(r"gemini-(\d+(?:\.\d+)*)", name)
    return tuple(int(x) for x in match.group(1).split(".")) if match else ()


def _is_stable(name: str) -> bool:
    return not any(k in name for k in ("preview", "exp", "lite", "latest"))


def _version_sort_key(name: str) -> tuple:
    """新しいバージョン → 安定版 → 名前 の順に並べるためのキー。"""
    return (tuple(-x for x in _version(name)) or (1,), not _is_stable(name), name)


def pick_default_model(models: list[str]) -> int:
    """既定で選ぶモデルのindexを返す（最新バージョンの安定版flashを優先）。"""
    flash = [m for m in models if "flash" in m]
    stable = [m for m in flash if _is_stable(m) and _version(m)]
    if stable:
        return models.index(max(stable, key=_version))
    if "gemini-flash-latest" in models:
        return models.index("gemini-flash-latest")
    return models.index(flash[0]) if flash else 0


def build_system_instruction(tool_instruction: str | None, user_instruction: str | None) -> str:
    parts = [BASE_SYSTEM_INSTRUCTION]
    if tool_instruction:
        parts.append(tool_instruction.strip())
    if user_instruction and user_instruction.strip():
        parts.append("## ユーザーの共通の好み・追加指示\n" + user_instruction.strip())
    return "\n\n".join(parts)


def stream_text(
    *,
    api_key: str,
    model: str,
    messages: list[Message],
    system_instruction: str,
    temperature: float,
) -> Iterator[str]:
    """会話履歴を渡して、生成テキストを少しずつ返すジェネレーター。"""
    contents = [
        types.Content(role=m["role"], parts=[types.Part.from_text(text=m["text"])])
        for m in messages
    ]
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
    )
    stream = get_client(api_key).models.generate_content_stream(
        model=model, contents=contents, config=config
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text


def describe_error(e: Exception) -> str:
    """例外をユーザー向けの日本語メッセージに変換する。"""
    if isinstance(e, errors.APIError):
        status = getattr(e, "code", None) or getattr(e, "status", "")
        hints = {
            400: "リクエスト内容に問題があります（APIキーの形式や入力内容を確認してください）。",
            401: "APIキーが無効です。",
            403: "APIキーに権限がありません。",
            404: "指定したモデルが見つかりません。サイドバーで別のモデルを選んでください。",
            429: "利用上限（レート制限）に達しました。少し待ってから再実行してください。",
            500: "Gemini側で一時的なエラーが発生しました。再実行してください。",
            503: "Geminiが混雑しています。少し待ってから再実行してください。",
        }
        hint = hints.get(status, "")
        return f"Gemini APIエラー ({status}): {hint}\n\n詳細: {e.message}"
    if isinstance(e, UnicodeEncodeError):
        return "APIキーに日本語や全角文字が含まれているため送信できません。サイドバーのAPIキーを貼り直してください。"
    return f"エラーが発生しました: {e}"
