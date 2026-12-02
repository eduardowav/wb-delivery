"""PostToolUse (Edit|Write): formata só o arquivo editado.

.py  -> ruff format + ruff check --fix (via uv, se existir)
.ts/.tsx/.js/.css/.json/.md -> prettier --write (via npx, se existir)
Nunca falha: se a ferramenta não existir ou der erro, sai com 0 em silêncio.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

PRETTIER_EXT = {".ts", ".tsx", ".js", ".jsx", ".css", ".json", ".md", ".yaml", ".yml"}


def run(cmd: list[str]) -> None:
    try:
        subprocess.run(cmd, capture_output=True, timeout=60, check=False)
    except (OSError, subprocess.SubprocessError):
        pass


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path:
        return 0
    file = Path(path)
    if not file.is_file() or "legado" in file.parts:
        return 0
    ext = file.suffix.lower()

    if ext == ".py":
        if shutil.which("uv"):
            run(["uv", "run", "--quiet", "ruff", "format", str(file)])
            run(["uv", "run", "--quiet", "ruff", "check", "--fix", "--quiet", str(file)])
        elif shutil.which("ruff"):
            run(["ruff", "format", str(file)])
            run(["ruff", "check", "--fix", "--quiet", str(file)])
    elif ext in PRETTIER_EXT:
        # Só formata se o projeto já tiver prettier instalado (evita download a cada edição).
        root = Path(__file__).resolve().parents[2]
        local = root / "frontend" / "node_modules" / ".bin"
        prettier = local / ("prettier.cmd" if sys.platform == "win32" else "prettier")
        if prettier.exists():
            run([str(prettier), "--write", "--log-level", "silent", str(file)])
    return 0


if __name__ == "__main__":
    sys.exit(main())
