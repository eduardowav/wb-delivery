"""Placa de veículo: Mercosul (AAA0A00) ou antiga (AAA0000), maiúscula e sem hífen."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from wb.shared_kernel.errors import DomainError


@dataclass(frozen=True, slots=True)
class Plate:
    value: str = field()

    def __post_init__(self) -> None:
        normalized = re.sub(r"[\s-]", "", self.value).upper()
        if not re.fullmatch(r"[A-Z]{3}\d[A-Z0-9]\d{2}", normalized):
            raise DomainError("PLACA_INVALIDA", "Placa inválida (use AAA0A00 ou AAA0000).")
        object.__setattr__(self, "value", normalized)
