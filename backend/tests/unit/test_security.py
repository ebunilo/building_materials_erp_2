from __future__ import annotations

import uuid

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    password_needs_rehash,
    verify_password,
)


def test_password_hash_and_verify() -> None:
    plain = "S3cur3P@ssw0rd!"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed)


def test_wrong_password_rejected() -> None:
    hashed = hash_password("correct_horse")
    assert not verify_password("wrong_horse", hashed)


def test_password_needs_rehash_fresh_hash() -> None:
    hashed = hash_password("test")
    # A freshly hashed password should not need rehashing
    assert not password_needs_rehash(hashed)


def test_create_and_decode_access_token() -> None:
    user_id = uuid.uuid4()
    token = create_access_token(user_id)
    payload = decode_token(token)
    assert payload["sub"] == str(user_id)
    assert payload["type"] == "access"


def test_create_and_decode_refresh_token() -> None:
    user_id = uuid.uuid4()
    token = create_refresh_token(user_id)
    payload = decode_token(token)
    assert payload["sub"] == str(user_id)
    assert payload["type"] == "refresh"
