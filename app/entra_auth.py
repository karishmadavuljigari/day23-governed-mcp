
import logging
from functools import lru_cache

import jwt
import requests
from jwt import PyJWKClient
from mcp.server.auth.provider import AccessToken

from app.config import settings

logger = logging.getLogger(__name__)

METADATA_URL = (
    f"https://login.microsoftonline.com/"
    f"{settings.entra_tenant_id}"
    "/.well-known/openid-configuration"
)

EXPECTED_ISSUER = (
    f"https://sts.windows.net/{settings.entra_tenant_id}/"
)


@lru_cache(maxsize=1)
def get_jwks_client() -> PyJWKClient:
    """Load Microsoft's public signing keys."""

    response = requests.get(METADATA_URL, timeout=10)
    response.raise_for_status()

    metadata = response.json()
    jwks_uri = metadata["jwks_uri"]

    return PyJWKClient(jwks_uri)


class EntraTokenVerifier:
    """Verify Microsoft Entra delegated access tokens for this API."""

    async def verify_token(self, token: str) -> AccessToken | None:
        """Return verified token information, or reject the token."""

        if not isinstance(token, str) or not token:
            return None

        if len(token) > 16 * 1024:
            logger.warning("Entra access token rejected: input exceeds size limit.")
            return None

        try:
            signing_key = (
                get_jwks_client()
                .get_signing_key_from_jwt(token)
            )

            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=settings.entra_api_audience,
                issuer=EXPECTED_ISSUER,
                options={
                    "require": ["exp", "iss", "aud"],
                },
            )

            if claims.get("tid") != settings.entra_tenant_id:
                raise ValueError("Unexpected Entra tenant")

            token_scopes = claims.get("scp", "").split()

            if "access_as_user" not in token_scopes:
                raise ValueError("Required delegated scope is missing")

            object_id = claims.get("oid")
            audience = claims.get("aud")

            if not isinstance(object_id, str) or not object_id:
                raise ValueError("Token has no valid object ID")

            if not isinstance(audience, str):
                raise TypeError("Token has an invalid audience")

            client_id = (
                claims.get("azp")
                or claims.get("appid")
                or "entra-client"
            )

            return AccessToken(
                token=token,
                client_id=client_id,
                scopes=token_scopes,
                expires_at=int(claims["exp"]),
                resource=audience,
                subject=object_id,
                claims=claims,
            )

        except Exception:
            logger.warning(
                "Entra access token validation failed.",
                exc_info=True,
            )
            return None
