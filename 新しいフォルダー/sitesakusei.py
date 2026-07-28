import sqlite3
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
import urllib.request
import xml.etree.ElementTree as ET

DB_PATH = Path(__file__).with_name("news.db")
print("使用中のDB:",DB_PATH)
#集めたいキーワード
KEYWORDS = [
    "うんこ",
    "脱糞",
    "脱糞事件",
    "AI"
]

#取得したいニュースサイトのRSS
RSS_FEEDS = [
    {
        "source":"ヤフーニュース",
        "url":"https://news.yahoo.co.jp/rss/categories/domestic.xml"
    },
    {
        "source":"主要ニュース",
        "url":"https://news.yahoo.co.jp/rss/categories/domestic.xml"
    },
    {
        "source":"媒体社別RSS",
        "url":"https://news.yahoo.co.jp/rss/media/wordleaf/all.xml"
    }
]


def parse_feed(url: str):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=10) as response:
            data = response.read()
    except Exception:
        return SimpleNamespace(bozo=True, entries=[])

    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return SimpleNamespace(bozo=True, entries=[])

    entries = []
    channel = root.find("channel")
    if channel is not None:
        for item in channel.findall("item"):
            entries.append(SimpleNamespace(
                title=item.findtext("title", ""),
                summary=item.findtext("description", ""),
                link=item.findtext("link", ""),
                published=item.findtext("pubDate", "")
            ))
        return SimpleNamespace(bozo=False, entries=entries)

    namespaces = {"atom": "http://www.w3.org/2005/Atom"}
    if root.tag.endswith("feed") or "feed" in root.tag:
        atom_entries = root.findall("atom:entry", namespaces) or root.findall(".//entry")
        for item in atom_entries:
            title = item.findtext("atom:title", namespaces) or item.findtext("title", "")
            link = ""
            lnk = item.find("atom:link", namespaces) or item.find("link")
            if lnk is not None:
                link = lnk.attrib.get("href", "")
            summary = item.findtext("atom:summary", namespaces) or item.findtext("atom:content", namespaces) or item.findtext("summary", "") or item.findtext("content", "")
            published = item.findtext("atom:published", namespaces) or item.findtext("atom:updated", namespaces) or item.findtext("published", "") or item.findtext("updated", "")
            entries.append(SimpleNamespace(title=title, summary=summary, link=link, published=published))
        return SimpleNamespace(bozo=False, entries=entries)

    return SimpleNamespace(bozo=False, entries=[])


def create_database():
    """データベースと記事テーブルを作成する"""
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
        
    print("articlesテーブルを作成・確認しました")
        
def update_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                summary TEXT
            )
        """)

        #primary keyが主キー、AUTOINCREMENTが自動で番号を付加、not nullは空っぽダメ
        columns = conn.execute(
            "PRAGMA table_info(articles)"
        ).fetchall()
        #connは名前、columnsは箱でそこに＝で代入、executeは中身を実行、PRAGMA table_info(articles)は表の中身を持ってくるやつで
        #fetcallで表にしてまとめる

        column_names = [column[1] for column in columns]
        #[column[1]これが二列目の列名にあたるとこ、 for column in columnsはcolumnsの中身を順番に調べてく、実際はcolumnsの中身をcolumnって名前で受け取っていくって意味

        if "url" not in column_names:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN url TEXT"
            )
            #ALTER TABLEはテーブル構造変更
            print("url列を追加しました")

        if "source" not in column_names:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN source TEXT"
            )

        if "published_at" not in column_names:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN published_at TEXT"
            )

        if "matched_keyword" not in column_names:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN matched_keyword TEXT"
            )

        if "saved_at" not in column_names:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN saved_at TEXT"
            )

        if "click_count" not in column_names:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN click_count INTEGER DEFAULT 0"
            )

def find_keyword(title: str, summary: str):
    """タイトル・概要に含まれるキーワードを探す"""
    
    text = f"{title} {summary}".lower()
    
    for keyword in KEYWORDS:
        if keyword.lower() in text:
            return keyword
        
        
    return None


def save_article(article: dict):
    """新しい記事だけを保存する"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("""
                              INSERT OR IGNORE INTO articles(
                                  title,
                                  summary,
                                  url,
                                  source,
                                  published_at,
                                  matched_keyword,
                                  saved_at
                                  )
                                  VALUES(?,?,?,?,?,?,?)
                                  """,(
                                      article["title"],
                                      article["summary"],
                                      article["url"],
                                      article["source"],
                                      article["published_at"],
                                      article["matched_keyword"],
                                      datetime.now().isoformat(timespec="seconds")
                                  ))
    
    return cursor.rowcount > 0


def collect_news():
    saved_count = 0
    
    for feed_info in RSS_FEEDS:
        feed = parse_feed(feed_info["url"])
        
        if getattr(feed, "bozo",False):
            print(f"取得エラーの可能性: {feed_info['source']}")
            continue
            
        for entry in feed.entries:
            title = getattr(entry, "title", "") or ""
            summary = getattr(entry, "summary", "") or ""
            url = getattr(entry, "link", "") or ""
            published_at = getattr(entry, "published", "") or ""
            
            if not title or not url:
                continue
            
            matched_keyword = find_keyword(title, summary)
            
            if matched_keyword is None:
                continue
            
            article = {
                "title": title,
                "summary": summary,
                "url": url,
                "source": feed_info["source"],
                "published_at": published_at,
                "matched_keyword": matched_keyword
            }
        
            if save_article(article):
                saved_count += 1
                print(f"保存: {matched_keyword}|{title}")
            
    print(f"新しく保存した記事:{saved_count}件")
    
if __name__=="__main__":
    create_database()
    update_database()
    collect_news()
    