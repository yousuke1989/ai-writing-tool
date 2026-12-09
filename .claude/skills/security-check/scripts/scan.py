"""セキュリティチェック用の機械的なスキャン。

プロジェクトのルートで実行する:
    PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe .claude/skills/security-check/scripts/scan.py

ファイルは読むだけで、何も変更しない。秘密の値は伏せて表示する。
"""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path.cwd()
SKIP_DIRS = {".venv", "venv", "__pycache__", ".git", "node_modules", ".agents", ".claude"}
TEXT_SUFFIXES = {".py", ".md", ".txt", ".toml", ".bat", ".cmd", ".ps1", ".json", ".yaml", ".yml", ".cfg", ".ini", ".example", ""}

SECRET_PATTERNS = [
    ("Google/Gemini APIキー", re.compile(r"AIza[0-9A-Za-z_\-]{35}")),
    ("OpenAI系のキー", re.compile(r"sk-(?:proj-|ant-)?[A-Za-z0-9_\-]{20,}")),
    ("秘密の値の直書き", re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*[\"']([^\"'\s]{12,})[\"']")),
]
PLACEHOLDERS = ("your-api-key-here", "xxxx", "example", "<", "dummy")

RISKY_CODE = [
    ("unsafe_allow_html=True（HTMLをそのまま表示）", re.compile(r"unsafe_allow_html\s*=\s*True")),
    ("st.html / components.html（HTMLの表示）", re.compile(r"\bst\.html\(|components\.(?:v1\.)?html\(")),
    ("eval / exec", re.compile(r"(?<![\w.])(?:eval|exec)\(")),
    ("pickle の読み込み", re.compile(r"pickle\.loads?\(")),
    ("外部コマンドの実行", re.compile(r"subprocess\.|os\.system\(|os\.popen\(|shell\s*=\s*True")),
    ("外部への通信", re.compile(r"requests\.(?:get|post|request)\(|urllib\.request|httpx\.")),
    ("ファイルの書き込み", re.compile(r"open\([^)]*[\"'][wa]b?[\"']|\.write_text\(|\.write_bytes\(")),
    ("APIキーを含む値の表示", re.compile(r"(?:print|st\.write|st\.code|st\.text|st\.json)\([^)]*(?:api_key|settings)")),
    ("st.exception（エラーの詳細表示）", re.compile(r"st\.exception\(")),
]


def mask(value: str) -> str:
    return value[:4] + "****" + value[-2:] if len(value) > 8 else "****"


def iter_files():
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.is_file() and (path.suffix.lower() in TEXT_SUFFIXES or path.name.startswith(".env")):
            yield path


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        try:
            return path.read_text(encoding="cp932", errors="ignore")
        except OSError:
            return ""


def section(title: str) -> None:
    print(f"\n## {title}")


def main() -> int:
    rel = lambda p: p.relative_to(ROOT).as_posix()  # noqa: E731
    files = list(iter_files())

    section("1. 秘密の値（APIキーなど）")
    env_files = [p for p in files if p.name == ".env"]
    found = False
    for path in files:
        if path.name == ".env":
            continue  # .env はキーを置く正しい場所。中身は表示しない
        for lineno, line in enumerate(read(path).splitlines(), 1):
            for label, pattern in SECRET_PATTERNS:
                for m in pattern.finditer(line):
                    value = m.group(m.lastindex or 0)
                    if any(ph in value.lower() for ph in PLACEHOLDERS):
                        continue
                    found = True
                    print(f"- [要確認] {rel(path)}:{lineno} に {label} らしき値: {mask(value)}")
    if not found:
        print("- コード・ドキュメント内に秘密の値らしき文字列は見つかりませんでした（.env を除く）")
    print(f"- .env ファイル: {'あり（中身は表示しません）' if env_files else 'なし'}")
    secrets_toml = ROOT / ".streamlit" / "secrets.toml"
    print(f"- .streamlit/secrets.toml: {'あり（中身は表示しません）' if secrets_toml.exists() else 'なし'}")

    section("2. .gitignore")
    gitignore = ROOT / ".gitignore"
    if not gitignore.exists():
        print("- [要確認] .gitignore がありません")
    else:
        entries = {line.strip() for line in read(gitignore).splitlines() if line.strip() and not line.startswith("#")}
        for needed in (".env", ".streamlit/secrets.toml"):
            mark = "OK" if needed in entries or needed.lstrip(".") in entries else "[要確認] 未登録"
            print(f"- {needed}: {mark}")

    section("3. Streamlit の設定（.streamlit/config.toml）")
    config_path = ROOT / ".streamlit" / "config.toml"
    server: dict = {}
    client: dict = {}
    if config_path.exists():
        try:
            config = tomllib.loads(read(config_path))
            server = config.get("server", {})
            client = config.get("client", {})
        except tomllib.TOMLDecodeError as e:
            print(f"- [要確認] config.toml を読めません: {e}")
    else:
        print("- config.toml がありません（すべて既定値）")
    address = server.get("address")
    start_bat = ROOT / "start.bat"
    bat_text = read(start_bat) if start_bat.exists() else ""
    bat_address = re.search(r"--server\.address[ =](\S+)", bat_text)
    if address in ("localhost", "127.0.0.1") or (bat_address and bat_address.group(1) in ("localhost", "127.0.0.1")):
        print(f"- server.address: {address or bat_address.group(1)}（このPCからだけ開ける）")
    else:
        print(f"- [要確認] server.address: {address or '未設定'} → 同じネットワークの他の端末からも開ける可能性あり")
    for key in ("enableXsrfProtection", "enableCORS"):
        if server.get(key) is False:
            print(f"- [要確認] server.{key} = false（既定の保護が無効）")
    print(f"- server.maxUploadSize: {server.get('maxUploadSize', '未設定（既定 200MB）')}")
    print(f"- client.showErrorDetails: {client.get('showErrorDetails', '未設定（既定値）')}")

    section("4. 注意が必要なコード（手がかり。問題かどうかはコードを読んで判断）")
    hit = False
    for path in files:
        if path.suffix != ".py":
            continue
        for lineno, line in enumerate(read(path).splitlines(), 1):
            for label, pattern in RISKY_CODE:
                if pattern.search(line):
                    hit = True
                    print(f"- {rel(path)}:{lineno} {label}: {line.strip()[:100]}")
    if not hit:
        print("- 該当なし")

    section("5. requirements.txt")
    req = ROOT / "requirements.txt"
    if req.exists():
        for line in read(req).splitlines():
            if line.strip() and not line.startswith("#"):
                print(f"- {line.strip()}")
    else:
        print("- requirements.txt がありません")

    return 0


if __name__ == "__main__":
    sys.exit(main())
