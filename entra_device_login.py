
import base64
import json

import msal

TENANT_ID = "a1dda975-92c5-4f48-b2c0-cdce5ea6675a"
CLIENT_ID = "c06e1aa9-752c-44bd-a1a1-5de600c7c301"
API_SCOPE = "api://fcfd6a35-39fb-4b3e-a87a-3420a1f1c858/access_as_user"

app = msal.PublicClientApplication(
    CLIENT_ID,
    authority=f"https://login.microsoftonline.com/{TENANT_ID}",
)

result = app.acquire_token_interactive(
    scopes=[API_SCOPE],
    prompt="select_account",
)

if "access_token" not in result:
    print("Sign-in failed:")
    print(result.get("error"))
    print(result.get("error_description"))
    raise SystemExit(1)

# Decode claims for inspection only; this does NOT verify the token.
payload = result["access_token"].split(".")[1]
payload += "=" * (-len(payload) % 4)
claims = json.loads(base64.urlsafe_b64decode(payload))

print("\nSign-in successful!")
print("\nToken claims:")

for key in (
    "aud", "iss", "tid", "oid", "scp",
    "roles", "ver", "preferred_username"
):
    if key in claims:
        print(f"{key}: {claims[key]}")
