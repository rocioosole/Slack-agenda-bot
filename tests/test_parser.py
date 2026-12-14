from datetime import date

import pytest

from src.utils.parser import parse_complete_command, parse_reminder_command

FIXED_TODAY = date(2026, 12, 9)


def test_parse_valid_single_word_subject() -> None:
    result = parse_reminder_command(
        "Algoritmos 2026-12-20 Entrega TP3",
        today=FIXED_TODAY,
    )
    assert result.subject == "Algoritmos"
    assert result.due_date == date(2026, 12, 20)
    assert result.description == "Entrega TP3"


def test_parse_valid_multi_word_subject() -> None:
    result = parse_reminder_command(
        "  Base de Datos   2026-12-15   Parcial 1  ",
        today=FIXED_TODAY,
    )
    assert result.subject == "Base de Datos"
    assert result.due_date == date(2026, 12, 15)
    assert result.description == "Parcial 1"


def test_parse_allows_today_date() -> None:
    result = parse_reminder_command(
        "Fisica 2026-12-09 Entrega hoy",
        today=FIXED_TODAY,
    )
    assert result.due_date == FIXED_TODAY


@pytest.mark.parametrize("raw_text", ["", "   "])
def test_parse_empty_input_raises(raw_text: str) -> None:
    with pytest.raises(ValueError, match="No ingresaste"):
        parse_reminder_command(raw_text, today=FIXED_TODAY)


def test_parse_missing_date_raises() -> None:
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        parse_reminder_command("Algoritmos Entrega TP3", today=FIXED_TODAY)


def test_parse_missing_subject_raises() -> None:
    with pytest.raises(ValueError, match="Falta la materia"):
        parse_reminder_command("2026-12-20 Entrega TP3", today=FIXED_TODAY)


def test_parse_missing_description_raises() -> None:
    with pytest.raises(ValueError, match="Falta la descripción"):
        parse_reminder_command("Algoritmos 2026-12-20", today=FIXED_TODAY)


def test_parse_non_padded_date_raises() -> None:
    with pytest.raises(ValueError, match="2 dígitos"):
        parse_reminder_command("Quimica 2026-6-20 Parcial", today=FIXED_TODAY)


def test_parse_invalid_calendar_date_raises() -> None:
    with pytest.raises(ValueError, match="no es válida"):
        parse_reminder_command("Quimica 2026-02-30 Parcial", today=FIXED_TODAY)


def test_parse_past_date_raises() -> None:
    with pytest.raises(ValueError, match="ya pasó"):
        parse_reminder_command("Quimica 2026-12-08 Parcial", today=FIXED_TODAY)


def test_parse_complete_command_valid() -> None:
    assert parse_complete_command("3") == 3
    assert parse_complete_command("  #12 ") == 12


@pytest.mark.parametrize("raw_text", ["", "  ", "abc", "0", "-5"])
def test_parse_complete_command_invalid(raw_text: str) -> None:
    with pytest.raises(ValueError):
        parse_complete_command(raw_text)

