import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

DB_NAME = "study_history.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Membuat tabel database SQLite jika belum ada."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS materi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_file TEXT NOT NULL,
            judul_materi TEXT NOT NULL,
            ringkasan TEXT NOT NULL,
            konten_json TEXT NOT NULL,
            tanggal_dibuat TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hasil_kuis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            materi_id INTEGER NOT NULL,
            skor INTEGER NOT NULL,
            benar INTEGER NOT NULL,
            total_soal INTEGER NOT NULL,
            tanggal_ujian TEXT NOT NULL,
            FOREIGN KEY (materi_id) REFERENCES materi(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def save_materi(nama_file: str, study_pack_dict: dict) -> int:
    """Menyimpan materi hasil AI ke database dan mengembalikan ID baru."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    cursor.execute(
        """
        INSERT INTO materi (nama_file, judul_materi, ringkasan, konten_json, tanggal_dibuat)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            nama_file,
            study_pack_dict["judul_materi"],
            study_pack_dict["ringkasan"],
            json.dumps(study_pack_dict, ensure_ascii=False),
            now,
        ),
    )
    materi_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return materi_id


def get_all_materi() -> List[Dict]:
    """Mengambil daftar riwayat materi tersimpan."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nama_file, judul_materi, tanggal_dibuat FROM materi ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_materi_by_id(materi_id: int) -> Optional[Dict]:
    """Mengambil detail lengkap satu materi beserta data JSON-nya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM materi WHERE id = ?", (materi_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    data = dict(row)
    data["study_pack"] = json.loads(data["konten_json"])
    return data


def delete_materi(materi_id: int):
    """Menghapus materi beserta riwayat kuisnya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM hasil_kuis WHERE materi_id = ?", (materi_id,))
    cursor.execute("DELETE FROM materi WHERE id = ?", (materi_id,))
    conn.commit()
    conn.close()


def save_quiz_result(materi_id: int, skor: int, benar: int, total_soal: int):
    """Menyimpan skor hasil pengerjaan kuis."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute(
        """
        INSERT INTO hasil_kuis (materi_id, skor, benar, total_soal, tanggal_ujian)
        VALUES (?, ?, ?, ?, ?)
        """,
        (materi_id, skor, benar, total_soal, now),
    )
    conn.commit()
    conn.close()


def get_quiz_history(materi_id: int) -> List[Dict]:
    """Mengambil riwayat skor kuis untuk suatu materi."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT skor, benar, total_soal, tanggal_ujian FROM hasil_kuis WHERE materi_id = ? ORDER BY id DESC",
        (materi_id,),
    )
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows
