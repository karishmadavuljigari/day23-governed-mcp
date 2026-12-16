import asyncio
from unittest.mock import patch

import pytest

from app.entra_auth import EntraTokenVerifier


@pytest.mark.parametrize('token', [None, '', 123, [], {}])
def test_verifier_rejects_missing_or_non_string_token(token):
    result = asyncio.run(EntraTokenVerifier().verify_token(token))
    assert result is None


def test_verifier_rejects_oversized_token_before_jwt_verification():
    token = 'A' * (16 * 1024 + 1)
    with patch('app.entra_auth.get_jwks_client') as mock_jwks:
        result = asyncio.run(EntraTokenVerifier().verify_token(token))
    assert result is None
    mock_jwks.assert_not_called()


def test_verifier_allows_16_kb_input_to_reach_verification():
    token = 'A' * (16 * 1024)
    with patch('app.entra_auth.get_jwks_client', side_effect=RuntimeError('mock')) as mock_jwks:
        result = asyncio.run(EntraTokenVerifier().verify_token(token))
    assert result is None
    mock_jwks.assert_called_once()
