from slack_bolt import App

from src.db.database import DeliveryRepository
from src.utils.parser import (
    COMPLETE_USAGE,
    REMINDER_USAGE,
    parse_complete_command,
    parse_reminder_command,
)


def register_command_handlers(app: App, repo: DeliveryRepository) -> None:
    """Registra los slash commands del bot en la instancia de Bolt."""

    @app.command("/recordatorio")
    def handle_recordatorio(ack, command: dict, respond) -> None:
        ack()
        user_id = command["user_id"]
        raw_text = command.get("text", "")

        try:
            reminder = parse_reminder_command(raw_text)
        except ValueError as exc:
            respond(f":warning: {exc}\n\n{REMINDER_USAGE}")
            return

        delivery_id = repo.add_delivery(
            user_id=user_id,
            subject=reminder.subject,
            due_date=reminder.due_date,
            description=reminder.description,
        )

        respond(
            f":white_check_mark: *Entrega #{delivery_id} guardada:*\n"
            f"• *Materia:* {reminder.subject}\n"
            f"• *Fecha:* {reminder.due_date.isoformat()}\n"
            f"• *Descripción:* {reminder.description}"
        )

    @app.command("/entregas")
    def handle_entregas(ack, command: dict, respond) -> None:
        ack()
        user_id = command["user_id"]
        user_items = repo.list_pending_deliveries(user_id)

        if not user_items:
            respond("No tenés entregas pendientes. Usá `/recordatorio` para agregar una.")
            return

        lines = ["*Tus entregas pendientes:*"]
        for item in user_items:
            lines.append(
                f"• `{item.due_date.isoformat()}` — *{item.subject}*: {item.description} _(ID #{item.id})_"
            )
        respond("\n".join(lines))

    @app.command("/completar")
    def handle_completar(ack, command: dict, respond) -> None:
        ack()
        user_id = command["user_id"]
        raw_text = command.get("text", "")

        try:
            delivery_id = parse_complete_command(raw_text)
        except ValueError as exc:
            respond(f":warning: {exc}\n\n{COMPLETE_USAGE}")
            return

        if repo.delete_delivery(delivery_id, user_id):
            respond(
                f":tada: ¡Entrega *#{delivery_id}* marcada como completada y eliminada de tus pendientes!"
            )
        else:
            respond(
                f":mag: No encontré ninguna entrega tuya con el ID *#{delivery_id}*. Usá `/entregas` para ver tus IDs."
            )
