import random
import re
from decimal import Decimal

import pytest

from wb.shared_kernel.address import Address
from wb.shared_kernel.delivery_code import DeliveryCode
from wb.shared_kernel.errors import DomainError
from wb.shared_kernel.geo import GeoPoint


class TestGeoPoint:
    def test_haversine_distance_between_known_points(self) -> None:
        # Belém: Ver-o-Peso → Aeroporto de Val-de-Cans ≈ 8 km em linha reta
        ver_o_peso = GeoPoint("-1.4526", "-48.5039")
        aeroporto = GeoPoint("-1.3847", "-48.4789")
        assert ver_o_peso.distance_km(aeroporto) == pytest.approx(
            Decimal("8.05"), abs=Decimal("0.1")
        )

    def test_distance_to_itself_is_zero(self) -> None:
        p = GeoPoint("-1.4", "-48.4")
        assert p.distance_km(p) == 0

    def test_distance_is_decimal(self) -> None:
        assert isinstance(GeoPoint("0", "0").distance_km(GeoPoint("0", "1")), Decimal)

    @pytest.mark.parametrize(("lat", "lon"), [("91", "0"), ("0", "181"), ("-90.1", "0")])
    def test_rejects_out_of_range(self, lat: str, lon: str) -> None:
        with pytest.raises(DomainError) as err:
            GeoPoint(lat, lon)
        assert err.value.code == "COORDENADA_INVALIDA"

    def test_rejects_null_island(self) -> None:
        # RN19: nunca gravar coordenada zero (frete sairia R$ 0,00)
        with pytest.raises(DomainError):
            GeoPoint.for_address("0", "0")


class TestAddress:
    def test_one_line_for_geocoding(self) -> None:  # RN19
        address = Address(
            cep="66.010-000",
            logradouro="Av. Presidente Vargas",
            numero="640",
            bairro="Campina",
            cidade="Belém",
            uf="pa",
        )
        assert address.cep == "66010000"
        assert address.uf == "PA"
        assert (
            address.one_line()
            == "Av. Presidente Vargas, 640, Campina, Belém - PA, 66010-000, Brasil"
        )

    def test_invalid_cep(self) -> None:
        with pytest.raises(DomainError) as err:
            Address(cep="123", logradouro="Rua", numero="1", bairro="B", cidade="C", uf="PA")
        assert err.value.code == "CEP_INVALIDO"


class TestDeliveryCode:  # RN11.2
    def test_generated_code_is_letter_plus_three_digits(self) -> None:
        for _ in range(200):
            assert re.fullmatch(r"[A-Z][0-9]{3}", DeliveryCode.generate().value)

    def test_generation_uses_injected_rng(self) -> None:
        rng = random.Random(42)
        assert DeliveryCode.generate(rng).value == DeliveryCode.generate(random.Random(42)).value

    def test_courier_input_is_normalized(self) -> None:
        assert DeliveryCode("A123").matches(" a123 ")
        assert not DeliveryCode("A123").matches("A124")

    def test_invalid_format(self) -> None:
        with pytest.raises(DomainError) as err:
            DeliveryCode("CSP-9584")
        assert err.value.code == "CSP_INVALIDO"
