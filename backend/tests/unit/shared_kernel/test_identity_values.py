import pytest

from wb.shared_kernel.contact import Email, Phone
from wb.shared_kernel.errors import DomainError
from wb.shared_kernel.plate import Plate
from wb.shared_kernel.tax_id import Cnpj, Cpf, tax_id_from


class TestCpf:  # RN01
    @pytest.mark.parametrize("raw", ["529.982.247-25", "52998224725", " 529 982 247 25 "])
    def test_valid_cpf_is_normalized_to_digits(self, raw: str) -> None:
        assert Cpf(raw).value == "52998224725"

    @pytest.mark.parametrize("raw", ["529.982.247-24", "111.111.111-11", "123", "abcdefghijk"])
    def test_invalid_cpf_is_rejected(self, raw: str) -> None:
        with pytest.raises(DomainError) as err:
            Cpf(raw)
        assert err.value.code == "CPF_INVALIDO"

    def test_formatted(self) -> None:
        assert Cpf("52998224725").formatted() == "529.982.247-25"


class TestCnpj:  # RN01
    def test_valid_numeric_cnpj(self) -> None:
        assert Cnpj("11.222.333/0001-81").value == "11222333000181"

    def test_valid_alphanumeric_cnpj(self) -> None:
        # CNPJ alfanumérico (Receita Federal, a partir de jul/2026); exemplo oficial
        assert Cnpj("12.ABC.345/01DE-35").value == "12ABC34501DE35"

    @pytest.mark.parametrize("raw", ["11.222.333/0001-82", "00000000000000", "1122233300018"])
    def test_invalid_cnpj_is_rejected(self, raw: str) -> None:
        with pytest.raises(DomainError) as err:
            Cnpj(raw)
        assert err.value.code == "CNPJ_INVALIDO"

    def test_tax_id_detects_type_by_length(self) -> None:
        assert isinstance(tax_id_from("529.982.247-25"), Cpf)
        assert isinstance(tax_id_from("11.222.333/0001-81"), Cnpj)


class TestPhone:  # RN02, D31
    @pytest.mark.parametrize(
        "raw",
        ["(91) 98888-7777", "91988887777", "+55 91 98888-7777", "5591988887777"],
    )
    def test_normalized_to_digits_with_country_code(self, raw: str) -> None:
        assert Phone(raw).value == "5591988887777"

    def test_landline_without_ninth_digit(self) -> None:
        assert Phone("(91) 3222-1111").value == "559132221111"

    @pytest.mark.parametrize("raw", ["98888-7777", "(01) 98888-7777", "abc", ""])
    def test_invalid(self, raw: str) -> None:
        with pytest.raises(DomainError) as err:
            Phone(raw)
        assert err.value.code == "TELEFONE_INVALIDO"


class TestEmail:  # RN02
    def test_lowercased(self) -> None:
        assert Email(" Maria@Exemplo.COM.br ").value == "maria@exemplo.com.br"

    @pytest.mark.parametrize("raw", ["maria", "maria@", "maria@exemplo", "a b@c.com"])
    def test_invalid(self, raw: str) -> None:
        with pytest.raises(DomainError) as err:
            Email(raw)
        assert err.value.code == "EMAIL_INVALIDO"


class TestPlate:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [("qen-9276", "QEN9276"), ("ABC1D23", "ABC1D23"), (" abc 1234 ", "ABC1234")],
    )
    def test_mercosul_and_old_formats(self, raw: str, expected: str) -> None:
        assert Plate(raw).value == expected

    def test_invalid(self) -> None:
        with pytest.raises(DomainError) as err:
            Plate("AB12345")
        assert err.value.code == "PLACA_INVALIDA"
