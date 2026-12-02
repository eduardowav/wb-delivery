"""Endereço estruturado (decisão D32) e a string limpa usada na geocodificação (RN19)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from wb.shared_kernel.errors import DomainError


@dataclass(frozen=True, slots=True)
class Address:
    cep: str
    logradouro: str
    numero: str
    bairro: str
    cidade: str
    uf: str
    complemento: str = ""

    def __post_init__(self) -> None:
        cep = re.sub(r"\D", "", self.cep)
        if len(cep) != 8:
            raise DomainError("CEP_INVALIDO", "CEP precisa ter 8 dígitos.")
        uf = self.uf.strip().upper()
        if not re.fullmatch(r"[A-Z]{2}", uf):
            raise DomainError("UF_INVALIDA", "UF inválida.")
        for name in ("logradouro", "numero", "bairro", "cidade"):
            if not getattr(self, name).strip():
                raise DomainError("ENDERECO_INCOMPLETO", f"Campo obrigatório: {name}.")
        object.__setattr__(self, "cep", cep)
        object.__setattr__(self, "uf", uf)

    def one_line(self) -> str:
        cep = f"{self.cep[:5]}-{self.cep[5:]}"
        return (
            f"{self.logradouro.strip()}, {self.numero.strip()}, {self.bairro.strip()}, "
            f"{self.cidade.strip()} - {self.uf}, {cep}, Brasil"
        )
