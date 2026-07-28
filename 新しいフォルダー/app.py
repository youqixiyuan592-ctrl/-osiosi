import os
import sqlite3
from pathlib import Path

from flask import Flask, render_template
from jinja2 import FileSystemLoader

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = (BASE_DIR / "templates").resolve()
DB_PATH = (BASE_DIR / "news.db").resolve()

# Flask では実行場所に依存しないよう、テンプレートの絶対パスを明示する
app = Flask(__name__, template_folder=str(TEMPLATE_DIR), root_path=str(BASE_DIR))
app.jinja_env.loader = FileSystemLoader(str(TEMPLATE_DIR))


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

#/は一番最初に実行されるやつで、@はデコレーター（こういう役割ですよって名札を付けるみたいな）で、Flaskの機能を使うためのやつ
def index():
    with sqlite3.connect(DB_PATH) as conn:
        #withは処理が終わると自動で接続を閉じる
        conn.row_factory = sqlite3.Row
        #おまじないで、行を辞書のように扱えるようにするやつ

        articles = conn.execute("""
            SELECT *
            FROM articles
            ORDER BY saved_at DESC
        """).fetchall()
        #selectは選ぶやつで、*は全部、fromはどこから、order byは並べ替えで、descは降順で、fetchallは全部持ってくるやつ

    return render_template("index.html", articles=articles)
#render（画面を作る）_templateはテンプレートを使うやつで、returnは呼び出し元に返す


if __name__ == "__main__":
    #このファイルが直接実行されたときだけ実行されるやつで、importされたときは実行されない
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
    #公開時は debug を off にし、環境変数 PORT を使う