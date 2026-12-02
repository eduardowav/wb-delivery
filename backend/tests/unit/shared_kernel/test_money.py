from decimal import Decimal

import pytest

from wb.shared_kernel.errors import DomainError
from wb.shared_kernel.money import Money, Quantity, Unit, UnitCost


class TestMoney:
    def test_accepts_decimal_str_and_int_but_never_float(self) -> None:
        assert Money("8.50") == Money(Decimal("8.5")) == Money(Decimal("8.50"))
        assert Money(5).amount == Decimal("5")
        with pytest.raises(TypeError):
            Money(8.5)  # ty: ignore[invalid-argument-type]  # RN18: float é proibido

    def test_arithmetic_keeps_full_precision_until_rounded(self) -> None:
        third = Money("10") * Decimal("1") / 3
        assert third.amount == Decimal("10") / 3  # sem arredondar no meio (RN18)
        assert third.rounded() == Money("3.33")

    def test_rounds_half_up_only_when_asked(self) -> None:
        assert Money("2.345").rounded() == Money("2.35")
        assert Money("2.344").rounded() == Money("2.34")

    def test_sum_and_subtract(self) -> None:
        assert Money("450.00") + Money("500.00") + Money("15.00") == Money("965.00")
        assert Money("10") - Money("2.5") == Money("7.5")
        assert sum([Money("1"), Money("2")], Money.zero()) == Money("3")

    def test_display_is_brazilian_format(self) -> None:  # RN17
        assert Money("1250.5").display() == "R$ 1.250,50"
        assert Money("8.5").display() == "R$ 8,50"
        assert Money("-3").display() == "-R$ 3,00"

    def test_comparisons(self) -> None:
        assert Money("5") > Money("4.99")
        assert Money("0").is_zero()


class TestQuantity:
    def test_non_negative_with_unit(self) -> None:
        q = Quantity("1.500", Unit.KG)
        assert q.value == Decimal("1.5")
        with pytest.raises(DomainError) as err:
            Quantity("-1", Unit.KG)
        assert err.value.code == "QUANTIDADE_NEGATIVA"

    def test_subtract_cannot_go_below_zero(self) -> None:
        with pytest.raises(DomainError) as err:
            Quantity("1", Unit.LITRO) - Quantity("2", Unit.LITRO)
        assert err.value.code == "ESTOQUE_INSUFICIENTE"

    def test_units_must_match(self) -> None:
        with pytest.raises(DomainError) as err:
            Quantity("1", Unit.KG) + Quantity("1", Unit.LITRO)
        assert err.value.code == "UNIDADE_INCOMPATIVEL"

    def test_scale_by_factor(self) -> None:
        # ficha técnica: 0,080 kg de frango × 100 coxinhas = 8 kg
        assert Quantity("0.080", Unit.KG).times(Decimal("100")) == Quantity("8", Unit.KG)


class TestUnitCost:
    def test_from_purchase_keeps_six_decimals_and_is_exact(self) -> None:  # RN05
        cost = UnitCost.from_purchase(Money("100.00"), Quantity("3", Unit.KG))
        assert cost.value == Decimal("33.333333")

    def test_times_quantity_gives_money(self) -> None:
        cost = UnitCost("30.00")
        assert cost.times(Quantity("5", Unit.KG)) == Money("150.00")

    def test_rejects_zero_quantity(self) -> None:
        with pytest.raises(DomainError):
            UnitCost.from_purchase(Money("10"), Quantity("0", Unit.UND))
