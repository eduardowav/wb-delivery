"""Telefone e e-mail normalizados (RN02).

Telefone: só dígitos com DDI 55 (decisão D31), porque o contato nativo do Telegram
chega com o código do país e a homologação compara os dois.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from wb.shared_kernel.errors import DomainError

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$")


@dataclass(frozen=True, slots=True)
class Phone:
    value: str = field()

    def __post_init__(self) -> None:
        digits = re.sub(r"\D", "", self.value)
        if len(digits) in (10, 11):  # DDD + número, sem DDI
            digits = "55" + digits
        if not re.fullmatch(r"55[1-9][1-9]\d{8,9}", digits):
            raise DomainError("TELEFONE_INVALIDO", "Telefone inválido: informe DDD e número.")
        object.__setattr__(self, "value", digits)


@dataclass(frozen=True, slots=True)
class Email:
    value: str = field()

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not _EMAIL.fullmatch(normalized):
            raise DomainError("EMAIL_INVALIDO", "E-mail inválido.")
        object.__setattr__(self, "value", normalized)
