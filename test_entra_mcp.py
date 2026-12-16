
import asyncio
import base64
import json

import msal
from mcp import ClientSession
from mcp.client.streamable_http import (
    httpx2,
    streamable_http_client,
)

TENANT_ID = "a1dda975-92c5-4f48-b2c0-cdce5ea6675a"
CLIENT_ID = "c06e1aa9-752c-44bd-a1a1-5de600c7c301"

API_SCOPE = (
    "api://fcfd6a35-39fb-4b3e-a87a-3420a1f1c858/"
    "access_as_user"
)

MCP_URL = "http://127.0.0.1:8002/mcp"


async def main():
    app = msal.PublicClientApplication(
        CLIENT_ID,
        authority=f"https://login.microsoftonline.com/{TENANT_ID}",
    )

    result = app.acquire_token_interactive(
        scopes=[API_SCOPE],
        prompt="login",
        login_hint="employee.test@karishmadavuljigarigmail.onmicrosoft.com",
    )

    if "access_token" not in result:
        print("Entra sign-in failed:")
        print(result.get("error"))
        print(result.get("error_description"))
        return

    token = result["access_token"]

    # Decode claims for identity inspection only.
    payload = token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    claims = json.loads(base64.urlsafe_b64decode(payload))

    print("Entra sign-in successful.")
    print("Employee role:", claims.get("roles"))
    print("Scope:", claims.get("scp"))

    async with httpx2.AsyncClient(
        headers={"Authorization": f"Bearer {token}"},
        timeout=30.0,
    ) as http_client, streamable_http_client(
        MCP_URL,
        http_client=http_client,
    ) as (read_stream, write_stream), ClientSession(
        read_stream,
        write_stream,
    ) as session:

        await session.initialize()
        print("\nMCP authentication and initialization successful.")

        tools = await session.list_tools()
        print("\nAvailable MCP tools:")
        for tool in tools.tools:
            print("-", tool.name)

        print("\nCalling employee leave summary...")
        response = await session.call_tool(
            "get_leave_summary",
            arguments={},
        )

        print("\nTool result:")
        for item in response.content:
            if hasattr(item, "text"):
                print(item.text)

        if response.is_error:
            print("\nThe MCP tool returned an error.")


if __name__ == "__main__":
    asyncio.run(main())
