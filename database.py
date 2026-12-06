import sqlite3
from typing import Any, Optional


class LibraryDatabase:
    """Öğrenci kütüphane kayıtlarını SQLite üzerinde saklayan veri katmanı."""

    def __init__(self, db_path: str = "library.db") -> None:
        self.db_path = db_path
        self._init_table()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_table(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS library_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            tc_no TEXT NOT NULL,
            book_title TEXT NOT NULL,
            borrow_days INTEGER NOT NULL
        )
        """
        with self._connect() as conn:
            conn.execute(query)
            conn.commit()

    def create_record(
        self,
        student_name: str,
        tc_no: str,
        book_title: str,
        borrow_days: int,
    ) -> int:
        """Yeni ödünç/kayıt satırı ekler ve oluşan ID'yi döndürür."""
        query = """
        INSERT INTO library_records (student_name, tc_no, book_title, borrow_days)
        VALUES (?, ?, ?, ?)
        """
        with self._connect() as conn:
            cursor = conn.execute(query, (student_name, tc_no, book_title, borrow_days))
            conn.commit()
            return int(cursor.lastrowid)

    def get_record_by_id(self, record_id: int) -> Optional[dict[str, Any]]:
        """ID'ye göre tek bir kayıt getirir."""
        query = """
        SELECT id, student_name, tc_no, book_title, borrow_days
        FROM library_records
        WHERE id = ?
        """
        with self._connect() as conn:
            row = conn.execute(query, (record_id,)).fetchone()
            return dict(row) if row else None

    def list_records(self) -> list[dict[str, Any]]:
        """Tüm kayıtları ID sırasıyla listeler."""
        query = """
        SELECT id, student_name, tc_no, book_title, borrow_days
        FROM library_records
        ORDER BY id ASC
        """
        with self._connect() as conn:
            rows = conn.execute(query).fetchall()
            return [dict(row) for row in rows]

    def delete_record(self, record_id: int) -> bool:
        """Parametreli sorgu ile verilen ID'ye sahip kaydı siler."""
        query = "DELETE FROM library_records WHERE id = ?"
        with self._connect() as conn:
            cursor = conn.execute(query, (record_id,))
            conn.commit()
            return cursor.rowcount > 0
