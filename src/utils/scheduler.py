from datetime import date, datetime, timedelta
import logging

from apscheduler.schedulers.background import BackgroundScheduler
from slack_bolt import App
from slack_sdk.errors import SlackApiError

from src.db.database import DeliveryRepository

logger = logging.getLogger(__name__)


def send_due_tomorrow_reminders(
    client,
    repo: DeliveryRepository,
    today: date | None = None,
) -> int:
    """Envía un DM a cada usuario con entregas programadas para mañana.

    Devuelve la cantidad de recordatorios enviados correctamente.
    """
    tomorrow = (today or date.today()) + timedelta(days=1)
    deliveries = repo.get_deliveries_due_on(tomorrow, only_unnotified=True)

    sent_count = 0
    for delivery in deliveries:
        try:
            dm = client.conversations_open(users=[delivery.user_id])
            channel_id = dm["channel"]["id"]
            client.chat_postMessage(
                channel=channel_id,
                text=(
                    f":bell: *¡Recordatorio de entrega para mañana!*\n"
                    f"• *Materia:* {delivery.subject}\n"
                    f"• *Fecha:* {delivery.due_date.isoformat()}\n"
                    f"• *Descripción:* {delivery.description}"
                ),
            )
            repo.mark_notified(delivery.id)
            sent_count += 1
            logger.info(
                "Recordatorio enviado a %s por entrega #%s (%s).",
                delivery.user_id,
                delivery.id,
                delivery.subject,
            )
        except SlackApiError as exc:
            logger.error(
                "Error de Slack al enviar recordatorio #%s: %s",
                delivery.id,
                exc.response.get("error", str(exc)),
            )
        except Exception:
            logger.exception("Error inesperado al enviar recordatorio #%s", delivery.id)

    return sent_count


def start_scheduler(
    app: App,
    repo: DeliveryRepository,
    interval_minutes: int = 60,
) -> BackgroundScheduler:
    """Inicia el BackgroundScheduler que revisa entregas próximas periódicamente."""
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        send_due_tomorrow_reminders,
        trigger="interval",
        minutes=interval_minutes,
        next_run_time=datetime.now(),
        args=[app.client, repo],
        id="daily_delivery_reminders",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler iniciado (revisión cada %s minutos).", interval_minutes)
    return scheduler

