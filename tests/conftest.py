import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.database import Base, get_db

# Isolated test database - separate file, wiped and recreated for every test
# session, so tests never depend on or corrupt your real evalnlp.db.
TEST_DB_URL = "sqlite:///./test_evalnlp.db"

engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()  # release the SQLite file handle before deleting it (Windows-specific fix)
    import os
    if os.path.exists("test_evalnlp.db"):
        try:
            os.remove("test_evalnlp.db")
        except PermissionError:
            pass  # harmless if it still can't be removed - next run overwrites it anyway


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def registered_user(client):
    """Registers and logs in a fresh user, returns the auth headers to use."""
    client.post("/auth/register", json={
        "email": "pytest_user@example.com",
        "password": "testPassword123",
        "full_name": "Pytest User",
    })
    response = client.post("/auth/login", json={
        "email": "pytest_user@example.com",
        "password": "testPassword123",
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}