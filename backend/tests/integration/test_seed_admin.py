import pytest

from app.repositories.users import UserRepository
from app.seed_admin import SeedError, main, seed_admin
from app.security.passwords import verify_password
from tests.integration.api_helpers import JWT_SECRET, PASSWORD

EMAIL = "admin@example.com"


def stored(db_session, email=EMAIL):
    db_session.expire_all()
    return UserRepository(db_session).get_by_email(email)


def test_creates_an_admin_with_a_hashed_password(db_session):
    assert seed_admin(db_session, " Admin@Example.com ", PASSWORD) is True

    admin = stored(db_session)
    assert admin.role == "admin"
    assert verify_password(PASSWORD, admin.password_hash)


def test_running_it_again_changes_nothing(db_session):
    seed_admin(db_session, EMAIL, PASSWORD)

    assert seed_admin(db_session, EMAIL, "a different password") is False
    assert verify_password(PASSWORD, stored(db_session).password_hash)


def test_refuses_to_promote_an_account_someone_registered(client, db_session):
    # Otherwise anyone could register the admin's address first and be promoted.
    client.post("/api/auth/register", json={"email": EMAIL, "password": PASSWORD})

    with pytest.raises(SeedError):
        seed_admin(db_session, EMAIL, PASSWORD)

    assert stored(db_session).role == "user"


@pytest.mark.parametrize(
    "email, password", [(EMAIL, "short"), ("not-an-email", PASSWORD)], ids=["weak-password", "bad-email"]
)
def test_applies_the_registration_rules(db_session, email, password):
    with pytest.raises(SeedError) as error:
        seed_admin(db_session, email, password)

    assert password not in str(error.value)
    assert stored(db_session, email) is None


def test_command_reads_the_environment_and_the_admin_can_log_in(monkeypatch, database_url, client):
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)
    monkeypatch.setenv("ADMIN_EMAIL", EMAIL)
    monkeypatch.setenv("ADMIN_PASSWORD", PASSWORD)

    main()

    response = client.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert response.json()["user"]["role"] == "admin"


def test_command_explains_which_variables_are_missing(monkeypatch, database_url):
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)
    monkeypatch.setenv("ADMIN_EMAIL", "")
    monkeypatch.setenv("ADMIN_PASSWORD", "")

    with pytest.raises(SystemExit) as exit_error:
        main()

    assert "ADMIN_EMAIL and ADMIN_PASSWORD" in str(exit_error.value)


def test_command_exits_with_the_reason_when_refused(monkeypatch, database_url, client):
    client.post("/api/auth/register", json={"email": EMAIL, "password": PASSWORD})
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)
    monkeypatch.setenv("ADMIN_EMAIL", EMAIL)
    monkeypatch.setenv("ADMIN_PASSWORD", PASSWORD)

    with pytest.raises(SystemExit) as exit_error:
        main()

    assert "Admin not created" in str(exit_error.value)
