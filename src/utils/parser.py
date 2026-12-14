from dataclasses import dataclass
from datetime import date, datetime
import re

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATE_TOKEN_PATTERN = re.compile(r"(?<!\S)(\d{4}-\d{1,2}-\d{1,2})(?!\S)")

REMINDER_USAGE = (
    "*Uso correcto:* `/recordatorio <materia> <YYYY-MM-DD> <descripción>`\n"
    "*Ejemplo:* `/recordatorio Base de Datos 2026-12-20 Entrega TP3`"
)

COMPLETE_USAGE = (
    "*Uso correcto:* `/completar <ID>`\n"
    "*Ejemplo:* `/completar 1`"
)


@dataclass(frozen=True)
class ReminderInput:
    """Datos validados de una entrega ingresada por el usuario."""

    subject: str
    due_date: date
    description: str


def parse_reminder_command(text: str, today: date | None = None) -> ReminderInput:
    """Parsea y valida el texto del comando /recordatorio.

    Espera el formato: `<materia> <YYYY-MM-DD> <descripción>`.
    Soporta materias con espacios (ej: `Base de Datos`).
    Lanza `ValueError` con un mensaje descriptivo si el formato o la fecha son inválidos.
    """
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("No ingresaste ningún dato.")

    match = DATE_TOKEN_PATTERN.search(cleaned)
    if not match:
        raise ValueError(
            "No encontré una fecha con formato `YYYY-MM-DD` (ej: `2026-12-20`)."
        )

    subject = cleaned[: match.start()].strip()
    date_str = match.group(1)
    description = cleaned[match.end() :].strip()

    if not subject:
        raise ValueError("Falta la materia antes de la fecha.")
    if not description:
        raise ValueError("Falta la descripción después de la fecha.")

    if not DATE_PATTERN.match(date_str):
        raise ValueError(
            f"La fecha `{date_str}` debe usar 2 dígitos para mes y día, con formato `YYYY-MM-DD` (ej: `2026-06-20`)."
        )

    try:
        parsed_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"La fecha `{date_str}` no es válida en el calendario.") from exc

    reference_today = today or date.today()
    if parsed_date < reference_today:
        raise ValueError(
            f"La fecha `{date_str}` ya pasó. Ingresá una fecha igual o posterior a hoy (`{reference_today.isoformat()}`)."
        )

    return ReminderInput(subject=subject, due_date=parsed_date, description=description)


def parse_complete_command(text: str) -> int:
    """Parsea y valida el ID numérico del comando /completar."""
    cleaned = text.strip().lstrip("#")
    if not cleaned:
        raise ValueError("Tenés que indicar el ID de la entrega a completar.")

    if not cleaned.isdigit():
        raise ValueError(f"El ID `{cleaned}` debe ser un número entero positivo.")

    delivery_id = int(cleaned)
    if delivery_id <= 0:
        raise ValueError("El ID debe ser mayor a 0.")

    return delivery_id
