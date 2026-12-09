from datetime import date
from unittest.mock import MagicMock

from src.db.database import DeliveryRepository
from src.utils.scheduler import send_due_tomorrow_reminders


def test_send_due_tomorrow_reminders_notifies_once() -> None:
    repo = DeliveryRepository(":memory:")
    repo.init_db()

    today = date(2026, 12, 9)
    repo.add_delivery("U123", "Base de Datos", date(2026, 12, 10), "Parcial 1")
    repo.add_delivery("U123", "Algoritmos", date(2026, 12, 15), "TP3")

    fake_client = MagicMock()
    fake_client.conversations_open.return_value = {"channel": {"id": "D999"}}

    sent_first = send_due_tomorrow_reminders(fake_client, repo, today=today)
    assert sent_first == 1
    fake_client.conversations_open.assert_called_once_with(users=["U123"])
    fake_client.chat_postMessage.assert_called_once()
    assert fake_client.chat_postMessage.call_args.kwargs["channel"] == "D999"

    # Segunda ejecución no debe duplicar el aviso
    sent_second = send_due_tomorrow_reminders(fake_client, repo, today=today)
    assert sent_second == 0
    assert fake_client.chat_postMessage.call_count == 1

