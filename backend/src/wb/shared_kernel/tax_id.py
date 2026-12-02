"""CPF e CNPJ com dígito verificador (RN01).

O CNPJ aceita o formato alfanumérico da Receita Federal (vigente desde jul/2026):
12 primeiros caracteres em [0-9A-Z], 2 dígitos verificadores numéricos. O valor de
cada caractere no cálculo é `ord(c) - 48`, o que mantém o CNPJ numérico compatível.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from wb.shared_kernel.errors import DomainError

_CNPJ_WEIGHTS_1 = (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_CNPJ_WEIGHTS_2 = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


def _strip(raw: str) -> str:
    return re.sub(r"[\s./-]", "", raw).upper()


def _cpf_is_valid(digits: str) -> bool:
    if not re.fullmatch(r"\d{11}", digits) or len(set(digits)) == 1:
        return False
    for size in (9, 10):
        total = sum(int(d) * w for d, w in zip(digits[:size], range(size + 1, 1, -1), strict=True))
        check = (total * 10) % 11 % 10
        if check != int(digits[size]):
            return False
    return True


def _cnpj_check_digit(base: str, weights: tuple[int, ...]) -> int:
    total = sum((ord(c) - 48) * w for c, w in zip(base, weights, strict=True))
    remainder = total % 11
    return 0 if remainder < 2 else 11 - remainder


def _cnpj_is_valid(value: str) -> bool:
    if not re.fullmatch(r"[0-9A-Z]{12}\d{2}", value) or len(set(value)) == 1:
        return False
    first = _cnpj_check_digit(value[:12], _CNPJ_WEIGHTS_1)
    second = _cnpj_check_digit(value[:12] + str(first), _CNPJ_WEIGHTS_2)
    return value[12:] == f"{first}{second}"


@dataclass(frozen=True, slots=True)
class Cpf:
    value: str = field()

    def __post_init__(self) -> None:
        digits = _strip(self.value)
        if not _cpf_is_valid(digits):
            raise DomainError("CPF_INVALIDO", "CPF inválido.")
        object.__setattr__(self, "value", digits)

    def formatted(self) -> str:
        v = self.value
        return f"{v[:3]}.{v[3:6]}.{v[6:9]}-{v[9:]}"


@dataclass(frozen=True, slots=True)
class Cnpj:
    value: str = field()

    def __post_init__(self) -> None:
        normalized = _strip(self.value)
        if not _cnpj_is_valid(normalized):
            raise DomainError("CNPJ_INVALIDO", "CNPJ inválido.")
        object.__setattr__(self, "value", normalized)

    def formatted(self) -> str:
        v = self.value
        return f"{v[:2]}.{v[2:5]}.{v[5:8]}/{v[8:12]}-{v[12:]}"


type TaxId = Cpf | Cnpj


def tax_id_from(raw: str) -> TaxId:
    """Detecta CPF (11) ou CNPJ (14) pelo tamanho (RN01)."""
    return Cpf(raw) if len(_strip(raw)) == 11 else Cnpj(raw)
