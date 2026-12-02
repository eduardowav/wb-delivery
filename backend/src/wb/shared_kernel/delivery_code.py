"""CSP — Código de Segurança do Pedido (RN11.2): uma letra A–Z + 3 dígitos (ex.: A123)."""

from __future__ import annotations

import re
import secrets
import string
from dataclasses import dataclass, field
from typing import Protocol

from wb.shared_kernel.errors import DomainError

_PATTERN = re.compile(r"[A-Z][0-9]{3}")


class Chooser(Protocol):
    def choice(self, seq: str) -> str: ...


@dataclass(frozen=True, slots=True)
class DeliveryCode:
    value: str = field()

    def __post_init__(self) -> None:
        normalized = self.value.strip().upper()
        if not _PATTERN.fullmatch(normalized):
            raise DomainError("CSP_INVALIDO", "Código de entrega deve ser uma letra e 3 dígitos.")
        object.__setattr__(self, "value", normalized)

    @classmethod
    def generate(cls, rng: Chooser | None = None) -> DeliveryCode:
        """Gera com `secrets` (aleatório criptográfico); `rng` só para testes."""
        chooser: Chooser = rng or secrets.SystemRandom()
        letter = chooser.choice(string.ascii_uppercase)
        digits = "".join(chooser.choice(string.digits) for _ in range(3))
        return cls(letter + digits)

    def matches(self, typed: str) -> bool:
        """Compara o que o entregador digitou, ignorando espaços e caixa."""
        return secrets.compare_digest(self.value, typed.strip().upper())
