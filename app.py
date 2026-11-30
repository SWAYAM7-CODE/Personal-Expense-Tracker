from datetime import date, datetime
from collections import defaultdict
from flask import Flask, abort, flash, jsonify, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash
from config import Config

db = SQLAlchemy()
csrf = CSRFProtect()

INCOME_CATEGORIES = ["Salary", "Freelancing", "Business", "Investments", "Other income"]
EXPENSE_CATEGORIES = ["Food", "Transportation", "Shopping", "Education", "Entertainment", "Healthcare", "Bills", "Others"]


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    transactions = db.relationship("Transaction", backref="user", cascade="all, delete-orphan", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)
    transaction_type = db.Column(db.String(10), nullable=False)


class Transaction(db.Model):
    __tablename__ = "transactions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    description = db.Column(db.String(255), nullable=False, default="")
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    transaction_type = db.Column(db.String(10), nullable=False)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    csrf.init_app(app)

    @app.context_processor
    def inject_globals():
        return {"income_categories": INCOME_CATEGORIES, "expense_categories": EXPENSE_CATEGORIES, "today": date.today().isoformat()}

    def current_user():
        user_id = session.get("user_id")
        return db.session.get(User, user_id) if user_id else None

    def require_login():
        if not current_user():
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))

    def totals(user_id):
        records = Transaction.query.filter_by(user_id=user_id).all()
        income = sum(float(t.amount) for t in records if t.transaction_type == "income")
        expense = sum(float(t.amount) for t in records if t.transaction_type == "expense")
        return income, expense, income - expense

    @app.route("/")
    def index():
        return redirect(url_for("dashboard" if current_user() else "login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user(): return redirect(url_for("dashboard"))
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if len(name) < 2 or "@" not in email or len(password) < 8:
                flash("Use a name, valid email, and password of at least 8 characters.", "danger")
            elif User.query.filter_by(email=email).first():
                flash("That email address is already registered.", "danger")
            else:
                user = User(name=name, email=email); user.set_password(password)
                db.session.add(user); db.session.commit()
                flash("Account created. Please sign in.", "success")
                return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user(): return redirect(url_for("dashboard"))
        if request.method == "POST":
            user = User.query.filter_by(email=request.form.get("email", "").strip().lower()).first()
            if user and user.check_password(request.form.get("password", "")):
                session.clear(); session["user_id"] = user.id
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.", "danger")
        return render_template("login.html")

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear(); flash("You have been signed out.", "success")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    def dashboard():
        gate = require_login()
        if gate: return gate
        user = current_user(); income, expense, balance = totals(user.id)
        month_expense = sum(float(t.amount) for t in Transaction.query.filter_by(user_id=user.id, transaction_type="expense").all() if t.date.year == date.today().year and t.date.month == date.today().month)
        recent = Transaction.query.filter_by(user_id=user.id).order_by(Transaction.date.desc(), Transaction.id.desc()).limit(6).all()
        return render_template("dashboard.html", income=income, expense=expense, balance=balance, monthly_savings=income-expense, month_expense=month_expense, recent=recent, chart_data=chart_payload(user.id))

    def parse_transaction(form):
        try:
            amount = float(form.get("amount", "0")); tx_date = datetime.strptime(form.get("date", ""), "%Y-%m-%d").date()
        except ValueError:
            return None, "Enter a valid amount and date."
        kind = form.get("transaction_type")
        category = form.get("category", "").strip()
        if amount <= 0 or kind not in ("income", "expense") or category not in (INCOME_CATEGORIES if kind == "income" else EXPENSE_CATEGORIES):
            return None, "Please provide valid transaction details."
        return {"amount": amount, "date": tx_date, "transaction_type": kind, "category": category, "description": form.get("description", "").strip()[:255]}, None

    @app.route("/transactions", methods=["GET", "POST"])
    def transactions():
        gate = require_login()
        if gate: return gate
        user = current_user()
        if request.method == "POST":
            values, error = parse_transaction(request.form)
            if error: flash(error, "danger")
            else:
                db.session.add(Transaction(user_id=user.id, **values)); db.session.commit(); flash("Transaction added.", "success")
                return redirect(url_for("transactions"))
        query = Transaction.query.filter_by(user_id=user.id)
        term = request.args.get("q", "").strip()
        kind = request.args.get("type", "")
        category = request.args.get("category", "")
        if term: query = query.filter(Transaction.description.ilike(f"%{term}%"))
        if kind in ("income", "expense"): query = query.filter_by(transaction_type=kind)
        if category: query = query.filter_by(category=category)
        return render_template("transactions.html", transactions=query.order_by(Transaction.date.desc(), Transaction.id.desc()).all())

    @app.route("/transactions/<int:transaction_id>/edit", methods=["POST"])
    def edit_transaction(transaction_id):
        gate = require_login()
        if gate: return gate
        tx = Transaction.query.filter_by(id=transaction_id, user_id=current_user().id).first_or_404()
        values, error = parse_transaction(request.form)
        if error: flash(error, "danger")
        else:
            for key, value in values.items(): setattr(tx, key, value)
            db.session.commit(); flash("Transaction updated.", "success")
        return redirect(url_for("transactions"))

    @app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
    def delete_transaction(transaction_id):
        gate = require_login()
        if gate: return gate
        tx = Transaction.query.filter_by(id=transaction_id, user_id=current_user().id).first_or_404()
        db.session.delete(tx); db.session.commit(); flash("Transaction deleted.", "success")
        return redirect(url_for("transactions"))

    @app.route("/reports")
    def reports():
        gate = require_login()
        if gate: return gate
        return render_template("reports.html", chart_data=chart_payload(current_user().id))

    @app.route("/profile", methods=["GET", "POST"])
    def profile():
        gate = require_login()
        if gate: return gate
        user = current_user()
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            if len(name) >= 2: user.name = name; db.session.commit(); flash("Profile updated.", "success")
            else: flash("Name must contain at least 2 characters.", "danger")
        return render_template("profile.html", user=user)

    @app.route("/api/charts")
    def chart_api():
        gate = require_login()
        if gate: return jsonify({"error": "Unauthorized"}), 401
        return jsonify(chart_payload(current_user().id))

    def chart_payload(user_id):
        records = Transaction.query.filter_by(user_id=user_id).all()
        months = defaultdict(lambda: {"income": 0, "expense": 0})
        categories = defaultdict(float)
        for tx in records:
            key = tx.date.strftime("%b %Y")
            months[key][tx.transaction_type] += float(tx.amount)
            if tx.transaction_type == "expense": categories[tx.category] += float(tx.amount)
        labels = list(months.keys())[-6:]
        return {"months": labels, "income": [months[m]["income"] for m in labels], "expenses": [months[m]["expense"] for m in labels], "categories": list(categories.keys()), "categoryTotals": list(categories.values())}

    return app


def seed_categories():
    if not Category.query.first():
        db.session.add_all([Category(name=x, transaction_type="income") for x in INCOME_CATEGORIES] + [Category(name=x, transaction_type="expense") for x in EXPENSE_CATEGORIES])
        db.session.commit()


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
