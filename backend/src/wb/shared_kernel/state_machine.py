"""Máquina de estados declarativa (cadastro T01–T11, pedido P01–P08).

Cada máquina é uma tabela de transições. `apply(estado, evento)` devolve a mudança
validada ou levanta `DomainError`. As regras do histórico (RN-HE04..06) são
garantidas aqui; a gravação em `historico_estados` fica na camada de aplicação.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Final

from wb.shared_kernel.errors import DomainError

ANY_NON_FINAL: Final = "*"
"""Origem coringa: qualquer estado não final (ex.: P08 cancelamento, T07)."""


@dataclass(frozen=True, slots=True)
class Transition:
    id: str
    source: str | None
    """Estado de origem; None = criação da entidade; ANY_NON_FINAL = qualquer não final."""
    event: str
    target: str


@dataclass(frozen=True, slots=True)
class StateChange:
    machine: str
    transition_id: str
    event: str
    previous: str | None
    new: str


class StateMachine:
    def __init__(
        self,
        *,
        name: str,
        states: Iterable[str],
        final_states: Iterable[str],
        transitions: Iterable[Transition],
        self_loop_ids: Iterable[str] = (),
    ) -> None:
        self.name = name
        self.states = frozenset(states)
        self.final_states = frozenset(final_states)
        self.transitions = tuple(transitions)
        self._self_loops = frozenset(self_loop_ids)
        self._validate_definition()

    def _validate_definition(self) -> None:
        if not self.final_states <= self.states:
            raise ValueError(f"{self.name}: estados finais fora da lista de estados")
        seen: set[tuple[str | None, str]] = set()
        for t in self.transitions:
            if t.target not in self.states:
                raise ValueError(f"{self.name}/{t.id}: destino desconhecido {t.target!r}")
            if t.source not in (None, ANY_NON_FINAL) and t.source not in self.states:
                raise ValueError(f"{self.name}/{t.id}: origem desconhecida {t.source!r}")
            if t.source == t.target and t.id not in self._self_loops:
                raise ValueError(f"{self.name}/{t.id}: ESTADO_SEM_MUDANCA não declarado (RN-HE06)")
            key = (t.source, t.event)
            if key in seen:
                raise ValueError(f"{self.name}/{t.id}: transição ambígua para {key}")
            seen.add(key)

    def is_final(self, state: str) -> bool:
        return state in self.final_states

    def apply(self, current: str | None, event: str) -> StateChange:
        if current is not None and current not in self.states:
            raise DomainError(
                "ESTADO_DESCONHECIDO",
                f"{current!r} não pertence à máquina {self.name} (RN-HE05).",
            )
        transition = self._find(current, event)
        return StateChange(
            machine=self.name,
            transition_id=transition.id,
            event=event,
            previous=current,
            new=transition.target,
        )

    def _find(self, current: str | None, event: str) -> Transition:
        for t in self.transitions:
            if t.event == event and t.source == current:
                return t
        if current is not None and not self.is_final(current):
            for t in self.transitions:
                if t.event == event and t.source == ANY_NON_FINAL:
                    return t
        raise DomainError(
            "TRANSICAO_INVALIDA",
            f"{self.name}: evento {event!r} não é permitido a partir de {current!r}.",
        )


def minutes_between(previous: datetime | None, now: datetime) -> int:
    """RN-HE08: minutos inteiros no estado anterior; 0 sem evento anterior; nunca negativo."""
    if previous is None:
        if now.tzinfo is None:
            raise ValueError("Use datetime com fuso (timestamps são do servidor, em UTC).")
        return 0
    if previous.tzinfo is None or now.tzinfo is None:
        raise ValueError("Use datetime com fuso (timestamps são do servidor, em UTC).")
    return max(0, int((now - previous).total_seconds() // 60))
