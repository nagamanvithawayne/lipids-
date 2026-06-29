from fastapi.testclient import TestClient
from app.main import app, get_db
from app.database import Base, test_engine, TestSessionLocal
from app.models import User, UserProfile
from app.auth import create_access_token
from app.utils import hash_password

client = TestClient(app)

# Setup and teardown
def setup_module(module):
    Base.metadata.create_all(bind=test_engine)

def teardown_module(module):
    Base.metadata.drop_all(bind=test_engine)

# Dependency override
def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Helper to create admin and return token
def create_admin_user():
    db = TestSessionLocal()
    admin_user = User(username="admin", hashed_password=hash_password("adminpassword"), role="admin")
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)

    profile = UserProfile(full_name="Admin User", email="admin@user.com", bio="admin bio", user_id=admin_user.id)
    db.add(profile)
    db.commit()
    db.close()

    return create_access_token({"sub": "admin", "role": "admin"})

# Test /register
def test_register_user():
    admin_token = create_admin_user()
    user_data = {
        "username": "testuser",
        "password": "testpassword",
        "role": "user",
        "full_name": "Test User",
        "email": "testuser@example.com",
        "bio": "This is a test user."
    }

    response = client.post(
        "/register",
        json=user_data,
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

# Test /login
def test_login_user():
    #test_register_user()  # ensure user exists

    login_data = {
        "username": "testuser",
        "password": "testpassword"
    }

    response = client.post("/login", json=login_data)
    assert response.status_code == 200
    assert "access_token" in response.json()

# Test /profile
def test_get_profile():
    #test_register_user()
    login_data = {
        "username": "testuser",
        "password": "testpassword"
    }
    login_response = client.post("/login", json=login_data)
    token = login_response.json()["access_token"]

    response = client.get("/profile", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

# Test /admin/users
def test_get_all_users():
    admin_token = create_access_token({"sub": "admin", "role": "admin"})
    #test_register_user()

    response = client.get("/admin/users", headers={"Authorization": f"Bearer {admin_token}"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)
