import pytest
from app import create_app, db, User, Transaction

@pytest.fixture()
def app():
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "SECRET_KEY": "test"})
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove(); db.drop_all()

@pytest.fixture()
def client(app): return app.test_client()

def register(client, email="sam@example.com"):
    return client.post("/register", data={"name":"Sam", "email":email, "password":"securepass"}, follow_redirects=True)
def login(client, email="sam@example.com"):
    return client.post("/login", data={"email":email,"password":"securepass"}, follow_redirects=True)
def add(client, kind="expense", amount="25"):
    category = "Food" if kind == "expense" else "Salary"
    return client.post("/transactions", data={"transaction_type":kind,"amount":amount,"category":category,"description":"Test entry","date":"2026-01-01"}, follow_redirects=True)

def test_registration_and_login(client):
    assert b"Account created" in register(client).data
    assert b"Good to see you" in login(client).data
def test_logout(client):
    register(client); login(client)
    assert b"signed out" in client.post("/logout", follow_redirects=True).data
def test_add_expense_and_income(client):
    register(client); login(client); add(client); add(client, "income", "100")
    page = client.get("/transactions").data
    assert b"Food" in page and b"Salary" in page
def test_edit_and_delete_transaction(client, app):
    register(client); login(client); add(client)
    with app.app_context(): tx = Transaction.query.first(); txid = tx.id
    response=client.post(f"/transactions/{txid}/edit", data={"transaction_type":"expense","amount":"30","category":"Food","description":"Changed","date":"2026-01-02"}, follow_redirects=True)
    assert b"Transaction updated" in response.data
    assert b"Transaction deleted" in client.post(f"/transactions/{txid}/delete", follow_redirects=True).data
def test_dashboard_calculations(client):
    register(client); login(client); add(client,"income","500"); add(client,"expense","125")
    page=client.get("/dashboard").data
    assert b"500.00" in page and b"125.00" in page and b"375.00" in page
def test_unauthorized_and_other_user_transaction(client, app):
    assert client.get("/dashboard").status_code == 302
    register(client); login(client); add(client)
    with app.app_context(): txid=Transaction.query.first().id
    client.post("/logout"); register(client,"other@example.com"); login(client,"other@example.com")
    assert client.post(f"/transactions/{txid}/delete").status_code == 404
