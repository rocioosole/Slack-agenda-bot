import logging
import os

from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from src.db.database import DeliveryRepository
from src.handlers.commands import register_command_handlers
from src.utils.scheduler import start_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def _get_required_env(name: str) -> str:
    """Obtiene una variable de entorno obligatoria o lanza un error claro."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Falta la variable de entorno '{name}'. "
            "Copiá .env.example a .env y completá tus tokens de Slack."
        )
    return value


def create_app(
    bot_token: str | None = None,
    repo: DeliveryRepository | None = None,
) -> App:
    """Crea y configura la instancia principal de la aplicación Bolt."""
    token = bot_token or _get_required_env("SLACK_BOT_TOKEN")
    app = App(token=token)

    if repo is None:
        db_path = os.getenv("DATABASE_PATH", "data/agenda.db")
        repo = DeliveryRepository(db_path)
        repo.init_db()

    @app.event("app_mention")
    def handle_app_mention(event: dict, say) -> None:
        user = event.get("user")
        say(f"¡Hola <@{user}>! Estoy conectado y listo para gestionar tus entregas.")

    register_command_handlers(app, repo)

    return app


def main() -> None:
    """Carga variables de entorno e inicia el bot en Socket Mode."""
    load_dotenv()
    db_path = os.getenv("DATABASE_PATH", "data/agenda.db")
    repo = DeliveryRepository(db_path)
    repo.init_db()

    app = create_app(repo=repo)
    app_token = _get_required_env("SLACK_APP_TOKEN")

    interval_minutes = int(os.getenv("REMINDER_CHECK_INTERVAL_MINUTES", "60"))
    scheduler = start_scheduler(app, repo, interval_minutes=interval_minutes)

    logger.info("Iniciando bot en Socket Mode...")
    handler = SocketModeHandler(app, app_token)
    try:
        handler.start()
    finally:
        scheduler.shutdown(wait=False)


if __name__ == "__main__":
    main()

