# Personal Expense Tracker

A responsive Flask application for recording income and expenses, viewing balances, and understanding spending through visual reports. It is intentionally structured to be easy to learn from while retaining production essentials: password hashing, CSRF protection, ownership checks, and CI.

## Features

- Secure registration, login, logout, and per-user sessions
- Add, edit, delete, search, and filter income or expense transactions
- Dashboard totals, recent activity, and Chart.js analytics
- MySQL production persistence via SQLAlchemy; isolated SQLite only in tests
- GitHub Actions test workflow and Render-ready deployment configuration

## Stack and layout

Flask, SQLAlchemy, Flask-WTF, MySQL/PyMySQL, vanilla HTML/CSS/JavaScript, Chart.js, and Pytest.

```text
app.py             Flask routes, models, validation
config.py          environment-based settings
templates/         responsive views
static/            CSS and JavaScript
database/schema.sql MySQL reference schema
tests/             automated tests
.github/workflows/ CI checks
```

## Local setup (Windows)

1. Create and activate a virtual environment: `py -m venv .venv` then `.\.venv\Scripts\Activate.ps1`.
2. Install packages: `pip install -r requirements.txt`.
3. Create the database by running `database/schema.sql` in MySQL, or allow SQLAlchemy to create tables on first launch.
4. Copy `.env.example` to `.env`, set a long `SECRET_KEY`, and configure `DATABASE_URL`. Load these environment variables in your shell or with your preferred environment loader. The supplied `database/schema.sql` creates the tables and categories.
5. Start: `flask --app app run --debug`.
6. Browse to `http://127.0.0.1:5000`.

Example connection string:

`mysql+pymysql://expense_user:strong_password@localhost:3306/expense_tracker`

Never commit `.env`; it is ignored by Git.

## Tests and CI

Run `pytest -q`. Tests use a temporary in-memory database and cover authentication, transaction CRUD, totals, and access control. GitHub Actions runs the same command for pushes and pull requests targeting `main`.

## Render deployment

Create a MySQL-compatible managed database (or use an external MySQL provider), then create a Render Web Service from this repository. Set `SECRET_KEY` and `DATABASE_URL` under Render environment variables. Use build command `pip install -r requirements.txt` and start command `gunicorn app:app`. Do not use Flask debug mode in production.

## Screenshots

Run the app locally and capture the dashboard and reports pages for this section.
