import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base
from app.dependencies import get_db

# Setup in-memory SQLite connection for testing
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(name="session")
def session_fixture():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(name="client")
def client_fixture(session):
    def override_get_db():
        try:
            yield session
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


# --- TESTS ---

def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Alice", "email": "alice@example.com", "password": "securepassword", "role": "member"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert "id" in data
    assert "password_hash" not in data

def test_login_user(client):
    client.post(
        "/api/v1/auth/register",
        json={"name": "Bob", "email": "bob@example.com", "password": "password123", "role": "member"},
    )
    
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "bob@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_create_book_unauthorized(client):
    client.post(
        "/api/v1/auth/register",
        json={"name": "Member", "email": "member@example.com", "password": "password123", "role": "member"},
    )
    
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "member@example.com", "password": "password123"},
    )
    token = login_resp.json()["access_token"]
    
    response = client.post(
        "/api/v1/books/",
        json={"title": "Test Book", "author": "Tester", "isbn": "9781234567890", "total_copies": 2},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403

# Test E: Verify custom length ISBN numbers are accepted (No 10-13 limit)
def test_create_book_with_custom_isbn_length(client):
    # 1. Register and Login Admin
    client.post(
        "/api/v1/auth/register",
        json={"name": "Admin User", "email": "admin@example.com", "password": "password123", "role": "admin"},
    )
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "password123"},
    )
    admin_token = admin_login.json()["access_token"]

    # 2. Try to create book with a short ISBN (3 chars)
    response_short = client.post(
        "/api/v1/books/",
        json={"title": "Short ISBN Book", "author": "Author A", "isbn": "123", "total_copies": 1},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response_short.status_code == 201
    assert response_short.json()["isbn"] == "123"

    # 3. Try to create book with a very long ISBN (20 chars)
    response_long = client.post(
        "/api/v1/books/",
        json={"title": "Long ISBN Book", "author": "Author B", "isbn": "12345678901234567890", "total_copies": 1},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response_long.status_code == 201
    assert response_long.json()["isbn"] == "12345678901234567890"

def test_borrow_and_return_book(client):
    # 1. Register and Login Admin
    client.post(
        "/api/v1/auth/register",
        json={"name": "Admin User", "email": "admin@example.com", "password": "password123", "role": "admin"},
    )
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "password123"},
    )
    admin_token = admin_login.json()["access_token"]
    
    # 2. Register and Login Member
    client.post(
        "/api/v1/auth/register",
        json={"name": "Member User", "email": "member@example.com", "password": "password123", "role": "member"},
    )
    member_login = client.post(
        "/api/v1/auth/login",
        json={"email": "member@example.com", "password": "password123"},
    )
    member_token = member_login.json()["access_token"]
    
    # 3. Create Category
    cat_resp = client.post(
        "/api/v1/categories/",
        json={"name": "Fiction"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert cat_resp.status_code == 201
    category_id = cat_resp.json()["id"]
    
    # 4. Create Book
    book_resp = client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code", 
            "author": "Robert C. Martin", 
            "isbn": "9780132350884", 
            "total_copies": 2,
            "category_id": category_id
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert book_resp.status_code == 201
    book_id = book_resp.json()["id"]
    
    # 5. Member borrows book
    borrow_resp = client.post(
        f"/api/v1/borrow/{book_id}",
        headers={"Authorization": f"Bearer {member_token}"}
    )
    assert borrow_resp.status_code == 201
    borrow_id = borrow_resp.json()["id"]
    assert borrow_resp.json()["status"] == "borrowed"
    
    # Verify book copies decreased
    get_book_resp = client.get(f"/api/v1/books/{book_id}")
    assert get_book_resp.json()["available_copies"] == 1
    
    # 6. Member returns book
    return_resp = client.post(
        f"/api/v1/borrow/{borrow_id}/return",
        headers={"Authorization": f"Bearer {member_token}"}
    )
    assert return_resp.status_code == 200
    assert return_resp.json()["borrow_record"]["status"] == "returned"
    
    # Verify book copies restored
    get_book_resp = client.get(f"/api/v1/books/{book_id}")
    assert get_book_resp.json()["available_copies"] == 2
