import sqlite3
import re
import os
from datetime import datetime

DB_FILE = os.environ.get("BLOG_DB", "blog.db")

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                slug TEXT UNIQUE NOT NULL,
                category TEXT DEFAULT 'General',
                content TEXT NOT NULL,
                published BOOLEAN NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        conn.commit()
        
        # Seed sample data if table is empty
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM posts")
        if cursor.fetchone()[0] == 0:
            seed_sample_data(conn)

def seed_sample_data(conn):
    sample_post = (
        "Welcome to Your New Blog CMS!",
        "welcome-to-your-new-blog-cms",
        "Getting Started",
        "# Hello World!\n\nWelcome to your new **Blog CMS** built with Python and Flask.\n\n### Key Features:\n- Full **Markdown** support\n- Clean minimalist responsive UI\n- Category filters\n- Admin post management\n\nEnjoy writing your thoughts!",
        1
    )
    conn.execute(
        "INSERT INTO posts (title, slug, category, content, published) VALUES (?, ?, ?, ?, ?)",
        sample_post
    )
    conn.commit()

def slugify(text):
    text = re.sub(r'[^\w\s-]', '', text.lower()).strip()
    return re.sub(r'[-\s]+', '-', text)

def get_all_posts(published_only=True, category=None):
    with get_db() as conn:
        query = "SELECT * FROM posts WHERE 1=1"
        params = []
        if published_only:
            query += " AND published = 1"
        if category:
            query += " AND category = ?"
            params.append(category)
        query += " ORDER BY created_at DESC"
        return conn.execute(query, params).fetchall()

def get_categories():
    with get_db() as conn:
        rows = conn.execute("SELECT DISTINCT category FROM posts WHERE published = 1").fetchall()
        return [r["category"] for r in rows if r["category"]]

def get_post_by_slug(slug):
    with get_db() as conn:
        return conn.execute("SELECT * FROM posts WHERE slug = ?", (slug,)).fetchone()

def get_post_by_id(post_id):
    with get_db() as conn:
        return conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

def create_post(title, category, content, published=True):
    base_slug = slugify(title) or "post"
    slug = base_slug
    counter = 1
    
    with get_db() as conn:
        while conn.execute("SELECT 1 FROM posts WHERE slug = ?", (slug,)).fetchone():
            slug = f"{base_slug}-{counter}"
            counter += 1
            
        conn.execute(
            "INSERT INTO posts (title, slug, category, content, published) VALUES (?, ?, ?, ?, ?)",
            (title, slug, category.strip() or "General", content, 1 if published else 0)
        )
        conn.commit()
    return slug

def update_post(post_id, title, category, content, published=True):
    with get_db() as conn:
        conn.execute(
            """UPDATE posts 
               SET title = ?, category = ?, content = ?, published = ?, updated_at = CURRENT_TIMESTAMP 
               WHERE id = ?""",
            (title, category.strip() or "General", content, 1 if published else 0, post_id)
        )
        conn.commit()

def delete_post(post_id):
    with get_db() as conn:
        conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
        conn.commit()
