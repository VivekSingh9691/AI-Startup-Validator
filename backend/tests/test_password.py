"""Password hashing tests."""

from app.authentication.password import hash_password, verify_password


def test_hash_and_verify_password():
    hashed = hash_password("securepassword123")
    assert hashed != "securepassword123"
    assert verify_password("securepassword123", hashed)
    assert not verify_password("wrongpassword", hashed)
