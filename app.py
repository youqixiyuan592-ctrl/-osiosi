import os
import sqlite3
from pathlib import Path

from flask import Flask, render_template

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))

DB_PATH = BASE_DIR / "news.db"
LEGACY_DB_PATH = BASE_DIR / "新しいフォルダー" / "news.db"
if not DB_PATH.exists() and LEGACY_DB_PATH.exists():
    DB_PATH = LEGACY_DB_PATH


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                summary TEXT,
                url TEXT NOT NULL UNIQUE,
                source TEXT,
                published_at TEXT,
                matched_keyword TEXT,
                saved_at TEXT NOT NULL,
                click_count INTEGER DEFAULT 0
            )
        """)


init_db()


@app.route("/")
def index():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        articles = conn.execute("""
            SELECT *
            FROM articles
            ORDER BY saved_at DESC
        """).fetchall()
    return render_template("index.html", articles=articles)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
