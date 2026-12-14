from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import sqlite3
from typing import Iterator


@dataclass(frozen=True)
class Delivery:
    """Representa una entrega almacenada en la base de datos."""

    id: int
    user_id: str
    subject: str
    due_date: date
    description: str
    notified_24h: bool = False


class DeliveryRepository:
    """Repositorio SQLite para gestionar entregas académicas."""

    def __init__(self, db_path: str | Path = "data/agenda.db") -> None:
        self.db_path = str(db_path)
        self._memory_conn: sqlite3.Connection | None = None

        if self.db_path == ":memory:":
            self._memory_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._memory_conn.row_factory = sqlite3.Row
        else:
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def _get_connection(self) -> Iterator[sqlite3.Connection]:
        """Provee una conexión SQLite con commit/rollback automático."""
        if self._memory_conn is not None:
            try:
                yield self._memory_conn
                self._memory_conn.commit()
            except Exception:
                self._memory_conn.rollback()
                raise
            return

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self) -> None:
        """Crea la tabla de entregas si todavía no existe."""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS deliveries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    description TEXT NOT NULL,
                    notified_24h INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def add_delivery(
        self,
        user_id: str,
        subject: str,
        due_date: date,
        description: str,
    ) -> int:
        """Inserta una nueva entrega y devuelve su ID generado."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO deliveries (user_id, subject, due_date, description)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, subject, due_date.isoformat(), description),
            )
            return int(cursor.lastrowid)

    def list_pending_deliveries(
        self,
        user_id: str,
        from_date: date | None = None,
    ) -> list[Delivery]:
        """Lista las entregas pendientes de un usuario ordenadas por fecha."""
        reference_date = (from_date or date.today()).isoformat()
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, user_id, subject, due_date, description, notified_24h
                FROM deliveries
                WHERE user_id = ? AND due_date >= ?
                ORDER BY due_date ASC, id ASC
                """,
                (user_id, reference_date),
            ).fetchall()

        return [self._row_to_delivery(row) for row in rows]

    def get_deliveries_due_on(
        self,
        target_date: date,
        only_unnotified: bool = True,
    ) -> list[Delivery]:
        """Obtiene entregas cuya fecha coincide con `target_date`."""
        query = """
            SELECT id, user_id, subject, due_date, description, notified_24h
            FROM deliveries
            WHERE due_date = ?
        """
        if only_unnotified:
            query += " AND notified_24h = 0"
        query += " ORDER BY id ASC"

        with self._get_connection() as conn:
            rows = conn.execute(query, (target_date.isoformat(),)).fetchall()

        return [self._row_to_delivery(row) for row in rows]

    def mark_notified(self, delivery_id: int) -> None:
        """Marca una entrega como notificada para evitar avisos duplicados."""
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE deliveries SET notified_24h = 1 WHERE id = ?",
                (delivery_id,),
            )

    def delete_delivery(self, delivery_id: int, user_id: str) -> bool:
        """Elimina una entrega del usuario indicado. Devuelve True si existía."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM deliveries WHERE id = ? AND user_id = ?",
                (delivery_id, user_id),
            )
            return cursor.rowcount > 0

    @staticmethod
    def _row_to_delivery(row: sqlite3.Row) -> Delivery:
        return Delivery(
            id=int(row["id"]),
            user_id=str(row["user_id"]),
            subject=str(row["subject"]),
            due_date=date.fromisoformat(str(row["due_date"])),
            description=str(row["description"]),
            notified_24h=bool(row["notified_24h"]),
        )

