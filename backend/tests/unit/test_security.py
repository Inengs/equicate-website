from app.modules.accounts.security import hash_password, verify_password


def test_argon2_password_hash_is_one_way_and_verifies() -> None:
    password = "a-long-example-password-123"
    password_hash = hash_password(password)
    assert password_hash.startswith("$argon2id$")
    assert password not in password_hash
    assert verify_password(password_hash, password)
    assert not verify_password(password_hash, "different-password-456")
