from datetime import date

import pytest

from src.db.database import DeliveryRepository


@pytest.fixture
def repo() -> DeliveryRepository:
    repository = DeliveryRepository(":memory:")
    repository.init_db()
    return repository


def test_add_and_list_pending_deliveries_sorted(repo: DeliveryRepository) -> None:
    repo.add_delivery("U1", "Algoritmos", date(2026, 12, 20), "TP3")
    repo.add_delivery("U1", "Discreta", date(2026, 12, 12), "Parcial 2")
    repo.add_delivery("U1", "Viejita", date(2026, 12, 1), "Ya pasó")
    repo.add_delivery("U2", "OtraUser", date(2026, 12, 14), "No debería verse")

    pending = repo.list_pending_deliveries("U1", from_date=date(2026, 12, 9))

    assert len(pending) == 2
    assert pending[0].subject == "Discreta"
    assert pending[0].due_date == date(2026, 12, 12)
    assert pending[1].subject == "Algoritmos"
    assert pending[1].due_date == date(2026, 12, 20)


def test_get_deliveries_due_on_and_mark_notified(repo: DeliveryRepository) -> None:
    target = date(2026, 12, 10)
    id1 = repo.add_delivery("U1", "Quimica", target, "Parcial 1")
    repo.add_delivery("U1", "Fisica", date(2026, 12, 11), "TP1")

    due = repo.get_deliveries_due_on(target, only_unnotified=True)
    assert len(due) == 1
    assert due[0].id == id1
    assert due[0].notified_24h is False

    repo.mark_notified(id1)

    due_after = repo.get_deliveries_due_on(target, only_unnotified=True)
    assert due_after == []

    all_due = repo.get_deliveries_due_on(target, only_unnotified=False)
    assert len(all_due) == 1
    assert all_due[0].notified_24h is True


def test_delete_delivery_respects_owner(repo: DeliveryRepository) -> None:
    id1 = repo.add_delivery("U1", "Quimica", date(2026, 12, 15), "Parcial 1")

    # Otro usuario no puede borrar la entrega
    assert repo.delete_delivery(id1, "U2") is False
    # ID inexistente devuelve False
    assert repo.delete_delivery(999, "U1") is False
    # El dueño sí puede completarla/borrarla
    assert repo.delete_delivery(id1, "U1") is True
    assert repo.list_pending_deliveries("U1", from_date=date(2026, 12, 9)) == []

