"""Tiny SQLite store for the music library and a few settings.

Location of the database file:
  Windows : %APPDATA%/HEISEI_WAVE/heisei_wave.db
  macOS   : ~/Library/Application Support/HEISEI_WAVE/heisei_wave.db
  Linux   : ~/.local/share/HEISEI_WAVE/heisei_wave.db
"""
import os
import sqlite3
import sys
from pathlib import Path

APP_FOLDER = "HEISEI_WAVE"
DB_NAME = "heisei_wave.db"


def data_dir() -> Path:
    if sys.platform.startswith("win"):
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    folder = base / APP_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    return folder


class MusicDatabase:
    def __init__(self, path=None):
        self.path = Path(path) if path else data_dir() / DB_NAME
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
        self._import_old_library()

    def _create_tables(self):
        with self.conn:
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS tracks (
                       path     TEXT PRIMARY KEY,
                       title    TEXT NOT NULL,
                       artist   TEXT NOT NULL DEFAULT '',
                       album    TEXT NOT NULL DEFAULT '',
                       duration INTEGER NOT NULL DEFAULT 0
                   )"""
            )
            self.conn.execute(
                "CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)"
            )

    def _import_old_library(self):
        """One-time, best-effort import from the old CITY_POP version."""
        if self.get_setting("imported_old") == "1":
            return
        self.set_setting("imported_old", "1")
        old = data_dir().parent / "CITY_POP" / "citypop.db"
        if not old.exists():
            return
        try:
            src = sqlite3.connect(old)
            rows = src.execute(
                "SELECT path, title, artist, album, duration FROM tracks"
            ).fetchall()
            src.close()
            with self.conn:
                self.conn.executemany(
                    "INSERT OR IGNORE INTO tracks VALUES (?,?,?,?,?)", rows
                )
        except Exception:
            pass  # a different layout? just start fresh

    # ---- tracks -------------------------------------------------------
    def get_tracks(self) -> list[dict]:
        rows = self.conn.execute(
            "SELECT path, title, artist, album, duration FROM tracks "
            "ORDER BY LOWER(title)"
        ).fetchall()
        return [dict(r) for r in rows]

    def add_track(self, track: dict) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO tracks (path, title, artist, album, duration) "
                "VALUES (?,?,?,?,?)",
                (
                    track["path"],
                    track.get("title", ""),
                    track.get("artist", ""),
                    track.get("album", ""),
                    int(track.get("duration", 0)),
                ),
            )

    def remove_track(self, path: str) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM tracks WHERE path = ?", (path,))

    # ---- settings -----------------------------------------------------
    def get_setting(self, key: str, default=None):
        row = self.conn.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        ).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                (key, value),
            )
