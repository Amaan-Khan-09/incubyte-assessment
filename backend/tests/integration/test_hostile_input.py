"""Odd characters must produce a client error, never a server crash."""

import pytest

from tests.integration.api_helpers import PASSWORD

# Sent as raw JSON escapes: a NUL byte and an unpaired UTF-16 surrogate.
BODIES = {
    "nul-in-email": r'{"email": "a\u0000b@example.com", "password": "%s"}' % PASSWORD,
    "surrogate-in-email": r'{"email": "a\ud800b@example.com", "password": "%s"}' % PASSWORD,
    "surrogate-in-password": r'{"email": "asha@example.com", "password": "abcdefgh\ud800"}',
}


@pytest.mark.parametrize("path", ["/api/auth/register", "/api/auth/login"])
@pytest.mark.parametrize("body", BODIES.values(), ids=BODIES.keys())
def test_unencodable_text_is_a_client_error(client, path, body):
    response = client.post(path, content=body, headers={"Content-Type": "application/json"})

    assert response.status_code in (401, 422)
