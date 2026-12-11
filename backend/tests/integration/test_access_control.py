"""The guards that event and booking routes will use.

No such route exists yet, so these tests mount two throwaway ones.
"""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from app.api.dependencies import AdminUser, CurrentUser
from app.repositories.users import UserRepository
from app.security.tokens import create_access_token
from tests.integration.api_helpers import JWT_SECRET

ONE_HOUR = timedelta(hours=1)


@pytest.fixture(autouse=True)
def guarded_routes(app):
    @app.get("/test/signed-in")
    def signed_in(user: CurrentUser):
        return {"id": user.id}

    @app.get("/test/admin-only")
    def admin_only(user: AdminUser):
        return {"id": user.id}


@pytest.fixture
def make_user(db_session):
    def make(role="user", email="asha@example.com"):
        user = UserRepository(db_session).add(email, "unused-hash", role)
        db_session.commit()
        return user

    return make


def bearer(user_id, **token_options) -> dict:
    token = create_access_token(user_id, JWT_SECRET, ONE_HOUR, **token_options)
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("path", ["/test/signed-in", "/test/admin-only"])
@pytest.mark.parametrize(
    "headers",
    [{}, {"Authorization": "Bearer nonsense"}, {"Authorization": "Basic YTpi"}],
    ids=["no-token", "bad-token", "wrong-scheme"],
)
def test_requests_without_a_valid_token_are_unauthorised(client, path, headers):
    response = client.get(path, headers=headers)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_expired_tokens_are_unauthorised(client, make_user):
    user = make_user()
    issued = datetime.now(UTC) - timedelta(hours=2)

    assert client.get("/test/signed-in", headers=bearer(user.id, now=issued)).status_code == 401


def test_a_token_for_a_removed_account_is_unauthorised(client, make_user, db_session):
    headers = bearer(make_user().id)
    db_session.execute(text("DELETE FROM users"))
    db_session.commit()

    assert client.get("/test/signed-in", headers=headers).status_code == 401


def test_a_signed_in_user_is_identified(client, make_user):
    user = make_user()

    response = client.get("/test/signed-in", headers=bearer(user.id))

    assert response.status_code == 200
    assert response.json() == {"id": user.id}


def test_an_ordinary_user_is_forbidden_from_admin_routes(client, make_user):
    response = client.get("/test/admin-only", headers=bearer(make_user().id))

    assert response.status_code == 403
    assert response.json() == {"detail": "Administrator access is required."}


def test_an_admin_can_use_admin_routes(client, make_user):
    admin = make_user(role="admin")

    assert client.get("/test/admin-only", headers=bearer(admin.id)).status_code == 200


def test_the_current_role_counts_not_the_role_when_the_token_was_issued(client, make_user, db_session):
    admin = make_user(role="admin")
    headers = bearer(admin.id)
    db_session.execute(text("UPDATE users SET role = 'user'"))
    db_session.commit()

    assert client.get("/test/admin-only", headers=headers).status_code == 403
