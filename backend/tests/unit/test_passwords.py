from app.security.passwords import hash_password, verify_password


def test_hash_is_argon2_and_does_not_contain_the_password():
    password_hash = hash_password("correct horse battery")

    assert password_hash.startswith("$argon2id$")
    assert "correct horse battery" not in password_hash


def test_same_password_hashes_differently_each_time():
    assert hash_password("same-password") != hash_password("same-password")


def test_verifies_only_the_matching_password():
    password_hash = hash_password("correct horse battery")

    assert verify_password("correct horse battery", password_hash) is True
    assert verify_password("wrong horse battery", password_hash) is False
