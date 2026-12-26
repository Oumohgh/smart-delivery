from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import HTTPException

from app.core.Enums import Statut, UserRole
from app.core.config import settings
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.modules.colis.service_impl import ColisServiceImpl, generate_tracking_number


@pytest.mark.unit
@pytest.mark.parametrize(("current", "successor"), zip(list(Statut)[:-1], list(Statut)[1:]))
def test_only_next_status_is_allowed(current, successor):
    ColisServiceImpl.validate_status_transition(current, successor)
    for other in set(Statut) - {successor}:
        with pytest.raises(HTTPException, match="400"):
            ColisServiceImpl.validate_status_transition(current, other)


@pytest.mark.unit
def test_delivered_is_terminal_and_numbers_are_distinct():
    with pytest.raises(HTTPException):
        ColisServiceImpl.validate_status_transition(Statut.LIVRE, Statut.CREE)
    numbers = {generate_tracking_number() for _ in range(100)}
    assert len(numbers) == 100
    assert all(number.startswith("SL-") and len(number) == 35 for number in numbers)


@pytest.mark.auth
def test_password_and_jwt_expiration():
    password = "test phrase for validation"
    digest = hash_password(password)
    assert password != digest
    assert hash_password(password) != digest
    assert verify_password(password, digest)
    assert not verify_password("wrong phrase", digest)

    token = create_access_token(42, UserRole.CLIENT.value)
    assert decode_access_token(token)["sub"] == "42"
    now = datetime.now(UTC)
    expired = jwt.encode(
        {"sub": "42", "role": "client", "iat": now - timedelta(minutes=2), "exp": now - timedelta(minutes=1)},
        settings.JWT_SECRET_KEY.get_secret_value(), algorithm=settings.JWT_ALGORITHM,
    )
    with pytest.raises(ValueError, match="expired"):
        decode_access_token(expired)
