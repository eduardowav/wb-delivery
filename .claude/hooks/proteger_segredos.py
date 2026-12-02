"""PreToolUse (Edit|Write): bloqueia edição de arquivos de segredo e do material legado.

Lê o JSON do hook na entrada padrão. Sai com código 2 (bloqueia) quando o alvo é
um .env real, uma chave ou algo dentro de docs/referencias/legado/.
"""

import json
import sys
from pathlib import PurePath


def main() -> int:
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path:
        return 0
    p = PurePath(path.replace("\\", "/"))
    name = p.name.lower()
    parts = [part.lower() for part in p.parts]

    is_env = (name == ".env" or name.startswith(".env.")) and name != ".env.example"
    is_key = name.endswith((".pem", ".key"))
    is_legacy = "legado" in parts and "referencias" in parts

    if is_env or is_key:
        print(
            f"Bloqueado: '{p.name}' guarda segredos. Edite à mão; use .env.example para documentar variáveis.",
            file=sys.stderr,
        )
        return 2
    if is_legacy:
        print(
            "Bloqueado: docs/referencias/legado/ é material original (contém token e GPS reais). Não edite.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
