# Minimalist Blog CMS

A modern, lightweight Blog Content Management System (CMS) built with Python, Flask, Markdown support, and SQLite.

## Features
- **Clean UI**: Responsive layout with modern typography and sleek dark accent styling.
- **Markdown Support**: Render post contents with rich formatting, code blocks, and lists.
- **CMS Admin Dashboard**: Complete post lifecycle management (Create, Read, Update, Delete, Publish/Draft statuses).
- **Category Filtering & Search**: Categorize posts and filter items quickly.
- **Zero Config Storage**: SQLite database auto-initialization.

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python main.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.

### 3. Run Tests
```bash
pytest
```

## Structure
- `main.py`: Flask application, routes, and custom template filters.
- `database.py`: SQLite initialization, queries, and data models.
- `templates/`: HTML templates rendered with Jinja2.
- `static/`: CSS stylesheet and static assets.
- `tests/`: Automated unit and integration tests.
