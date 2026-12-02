"""Dinheiro, quantidade e custo unitário — sempre Decimal, nunca float (RN18).

Arredondamento só acontece em `Money.rounded()` (ao persistir o valor final) e em
`Money.display()` (na tela). Etapas intermediárias mantêm a precisão completa.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

from wb.shared_kernel.errors import DomainError

_CENT = Decimal("0.01")
_UNIT_COST_PLACES = Decimal("0.000001")

type DecimalLike = Decimal | int | str


def to_decimal(value: DecimalLike) -> Decimal:
    """Converte para Decimal recusando float (RN18)."""
    if isinstance(value, float):
        raise TypeError("Use Decimal ou str para valores monetários e quantidades, nunca float.")
    if isinstance(value, bool):
        raise TypeError("bool não é um valor numérico válido.")
    return value if isinstance(value, Decimal) else Decimal(value)


@dataclass(frozen=True, slots=True, init=False)
class Money:
    amount: Decimal

    def __init__(self, amount: DecimalLike) -> None:
        object.__setattr__(self, "amount", to_decimal(amount))

    @classmethod
    def zero(cls) -> Money:
        return cls(Decimal(0))

    def __add__(self, other: Money) -> Money:
        return Money(self.amount + other.amount)

    def __radd__(self, other: Money | int) -> Money:
        # permite sum([...], Money.zero()) e sum([...]) começando de 0
        if other == 0:
            return self
        if not isinstance(other, Money):
            return NotImplemented
        return Money(other.amount + self.amount)

    def __sub__(self, other: Money) -> Money:
        return Money(self.amount - other.amount)

    def __mul__(self, factor: DecimalLike) -> Money:
        return Money(self.amount * to_decimal(factor))

    def __truediv__(self, divisor: DecimalLike) -> Money:
        return Money(self.amount / to_decimal(divisor))

    def __lt__(self, other: Money) -> bool:
        return self.amount < other.amount

    def __le__(self, other: Money) -> bool:
        return self.amount <= other.amount

    def __gt__(self, other: Money) -> bool:
        return self.amount > other.amount

    def __ge__(self, other: Money) -> bool:
        return self.amount >= other.amount

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Money) and self.amount == other.amount

    def __hash__(self) -> int:
        return hash(self.amount)

    def is_zero(self) -> bool:
        return self.amount == 0

    def rounded(self) -> Money:
        """Valor final com 2 casas (HALF_UP). Use só ao persistir/exibir."""
        return Money(self.amount.quantize(_CENT, rounding=ROUND_HALF_UP))

    def display(self) -> str:
        """Formato BR (RN17): R$ 1.250,50."""
        value = self.rounded().amount
        sign = "-" if value < 0 else ""
        integer, cents = f"{abs(value):,.2f}".split(".")
        return f"{sign}R$ {integer.replace(',', '.')},{cents}"


class Unit(StrEnum):
    UND = "UND"
    KG = "KG"
    LITRO = "LITRO"
    ML = "ML"
    BANDEJA = "BANDEJA"


@dataclass(frozen=True, slots=True, init=False)
class Quantity:
    value: Decimal
    unit: Unit

    def __init__(self, value: DecimalLike, unit: Unit) -> None:
        decimal_value = to_decimal(value)
        if decimal_value < 0:
            raise DomainError("QUANTIDADE_NEGATIVA", "Quantidade não pode ser negativa.")
        object.__setattr__(self, "value", decimal_value)
        object.__setattr__(self, "unit", unit)

    def _check_unit(self, other: Quantity) -> None:
        if other.unit != self.unit:
            raise DomainError(
                "UNIDADE_INCOMPATIVEL", f"Não dá para combinar {self.unit} com {other.unit}."
            )

    def __add__(self, other: Quantity) -> Quantity:
        self._check_unit(other)
        return Quantity(self.value + other.value, self.unit)

    def __sub__(self, other: Quantity) -> Quantity:
        self._check_unit(other)
        if other.value > self.value:
            raise DomainError(
                "ESTOQUE_INSUFICIENTE",
                f"Faltam {other.value - self.value} {self.unit}.",
            )
        return Quantity(self.value - other.value, self.unit)

    def times(self, factor: DecimalLike) -> Quantity:
        return Quantity(self.value * to_decimal(factor), self.unit)

    def is_zero(self) -> bool:
        return self.value == 0

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Quantity) and (self.value, self.unit) == (other.value, other.unit)

    def __hash__(self) -> int:
        return hash((self.value, self.unit))


@dataclass(frozen=True, slots=True, init=False)
class UnitCost:
    """Custo por unidade com 6 casas (numeric(14,6) no banco)."""

    value: Decimal

    def __init__(self, value: DecimalLike) -> None:
        decimal_value = to_decimal(value)
        if decimal_value < 0:
            raise DomainError("CUSTO_NEGATIVO", "Custo não pode ser negativo.")
        object.__setattr__(self, "value", decimal_value)

    @classmethod
    def from_purchase(cls, total: Money, quantity: Quantity) -> UnitCost:
        """RN05: custo do lote = valor total ÷ quantidade, congelado com 6 casas."""
        if quantity.is_zero():
            raise DomainError("QUANTIDADE_ZERO", "Quantidade comprada precisa ser maior que zero.")
        return cls((total.amount / quantity.value).quantize(_UNIT_COST_PLACES, ROUND_HALF_UP))

    def times(self, quantity: Quantity) -> Money:
        return Money(self.value * quantity.value)
