from datetime import UTC, datetime, timedelta

import pytest

from wb.shared_kernel.errors import DomainError
from wb.shared_kernel.state_machine import ANY_NON_FINAL, StateMachine, Transition, minutes_between

# Mini-máquina no formato das reais (T01–T11 / P01–P08)
MACHINE = StateMachine(
    name="CADASTRO",
    states={"lead_web", "lead_tg", "ativo", "cancelado"},
    final_states={"ativo", "cancelado"},
    transitions=[
        Transition("T01", None, "formulario_web_submetido", "lead_web"),
        Transition("T02", "lead_web", "telegram_compartilhou_numero", "lead_tg"),
        Transition("T04", "lead_tg", "usuario_enviou_dado", "lead_tg"),
        Transition("T05", "lead_tg", "usuario_confirmou_todos_dados", "ativo"),
        Transition("T07", ANY_NON_FINAL, "usuario_solicitou_cancelamento", "cancelado"),
    ],
    self_loop_ids={"T04"},
)


def test_creation_transition_from_nothing() -> None:
    change = MACHINE.apply(None, "formulario_web_submetido")
    assert (change.transition_id, change.previous, change.new) == ("T01", None, "lead_web")


def test_declared_self_loop_is_allowed() -> None:  # RN-HE06, T04
    change = MACHINE.apply("lead_tg", "usuario_enviou_dado")
    assert change.previous == change.new == "lead_tg"


def test_any_non_final_source() -> None:
    assert MACHINE.apply("lead_web", "usuario_solicitou_cancelamento").new == "cancelado"
    assert MACHINE.apply("lead_tg", "usuario_solicitou_cancelamento").new == "cancelado"
    with pytest.raises(DomainError):
        MACHINE.apply("ativo", "usuario_solicitou_cancelamento")


def test_unknown_transition_is_rejected_with_code() -> None:
    with pytest.raises(DomainError) as err:
        MACHINE.apply("lead_web", "usuario_confirmou_todos_dados")
    assert err.value.code == "TRANSICAO_INVALIDA"


def test_state_from_another_machine_is_rejected() -> None:  # RN-HE05
    with pytest.raises(DomainError) as err:
        MACHINE.apply("pedido_pendente", "usuario_enviou_dado")
    assert err.value.code == "ESTADO_DESCONHECIDO"


def test_undeclared_self_loop_is_a_definition_error() -> None:  # RN-HE06
    with pytest.raises(ValueError, match="ESTADO_SEM_MUDANCA"):
        StateMachine(
            name="X",
            states={"a"},
            final_states=set(),
            transitions=[Transition("X1", "a", "e", "a")],
        )


def test_transition_to_unknown_state_is_a_definition_error() -> None:
    with pytest.raises(ValueError):
        StateMachine(
            name="X",
            states={"a"},
            final_states=set(),
            transitions=[Transition("X1", "a", "e", "b")],
        )


def test_ambiguous_definition_is_rejected() -> None:
    with pytest.raises(ValueError):
        StateMachine(
            name="X",
            states={"a", "b", "c"},
            final_states=set(),
            transitions=[Transition("X1", "a", "e", "b"), Transition("X2", "a", "e", "c")],
        )


class TestMinutesBetween:  # RN-HE08
    def test_whole_minutes(self) -> None:
        start = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
        assert minutes_between(start, start + timedelta(minutes=7, seconds=59)) == 7

    def test_zero_when_no_previous_event(self) -> None:
        assert minutes_between(None, datetime(2026, 12, 2, tzinfo=UTC)) == 0

    def test_never_negative(self) -> None:
        now = datetime(2026, 12, 2, tzinfo=UTC)
        assert minutes_between(now, now - timedelta(minutes=5)) == 0

    def test_requires_timezone(self) -> None:
        with pytest.raises(ValueError):
            minutes_between(datetime(2026, 12, 2), datetime(2026, 12, 2))  # noqa: DTZ001
