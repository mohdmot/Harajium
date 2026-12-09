<p align="center">
    <img src="img/logo_en.png">
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
    <img src="https://img.shields.io/badge/MCP-Streamable_HTTP-6C47FF">
    <img src="https://img.shields.io/badge/Integration-Haraj-1683D8">
    <img src="https://img.shields.io/badge/Telegram-Optional-26A5E4?logo=telegram&logoColor=white">
    <br>
    <a href="README.ar.md">العربية</a>
</p>

# 

Harajium is an MCP server that helps an AI assistant search for items listed on Haraj, compare relevant listings, and review listing details and images. It can also retrieve comments and similar listings to help assess whether an item matches a user's needs.

Harajium can optionally log in to a Haraj account to post a comment when the user has authorized it. It can also send listing updates to Telegram after the user configures a bot. A local settings page opens automatically three seconds after the server starts. Account details, session tokens, and Telegram settings are saved in a settings file under the user's home directory, not in the project. These values are not sent as AI tool inputs.

## Requirements

- Python installed on your computer.
- The packages listed in `requirements.txt`.
- A browser for the local settings page (optional).
- An MCP client that supports remote MCP servers over Streamable HTTP when connecting through a tunnel.
- A Haraj account or Telegram bot only for features that need them. Searching does not require setting up Telegram.

## Install and run

Open PowerShell in the project folder and run:

```powershell
python -m pip install -r requirements.txt
python main.py
```

The settings page opens at `http://127.0.0.1:5000/` after three seconds. If it does not open automatically, enter that address manually. The page listens on localhost only and is not exposed through the tunnel.

Settings are stored at:

```text
%USERPROFILE%\.harajium\settings.json
```

This file is not encrypted; protect your Windows user account and do not share the file. When Haraj credentials are saved, the server attempts to log in automatically. If credentials are absent or login fails, searching continues without an account session. Password and token fields are never prefilled; leave them blank to keep the current value.

The MCP server listens on `127.0.0.1:8000` and uses Streamable HTTP. Keep this terminal open while using the server. Its local MCP endpoint is:

```text
http://127.0.0.1:8000/mcp
```

The server reads `AGENT.md` from the project directory automatically.

## Make the server reachable with a tunnel

A tunnel gives the MCP server a public HTTPS address that a remote MCP client can reach. First, start Harajium as described above. Then open a second terminal and start **one** of the following tunnels.

### Cloudflare Tunnel quick tunnel

Install `cloudflared` using the [official Cloudflare instructions](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/), then run:

```powershell
cloudflared tunnel --url http://127.0.0.1:8000
```

Cloudflare prints a temporary public address, usually ending in `trycloudflare.com`. Use that address with `/mcp` appended as the MCP server URL, for example:

```text
https://example.trycloudflare.com/mcp
```

### ngrok

Install ngrok and configure your ngrok account as described in the [official ngrok setup guide](https://ngrok.com/docs/getting-started/), then run:

```powershell
ngrok http 8000
```

Use the HTTPS forwarding address shown by ngrok, with `/mcp` appended, for example:

```text
https://example.ngrok-free.app/mcp
```

Keep both the Harajium server and the tunnel running. The temporary tunnel address may change when you restart the tunnel; update the MCP client connection if it does.

## Connect an MCP client

In the client, add a **remote MCP server** or **custom connector** that supports Streamable HTTP. Enter the tunnel URL ending in `/mcp` and save the connection. For ChatGPT, Grok, Claude, or another hosted client, the exact menu names and availability depend on the product, account, and region; look for its custom MCP connector or remote server settings. If the client asks for a transport, choose Streamable HTTP.

After connecting, start by calling `init_session`. The server's instructions require it before any other tool can be used. The client can then use tools such as `search_haraj`, `search_suggestions`, `get_similar_posts`, and `get_comments`. Account login is optional for searching; tools that act on a Haraj account, such as `submit_comment`, require login. Telegram notifications require Telegram settings to be configured first.

## Security notes

The server listens on localhost, but a tunnel makes it reachable from the internet. This project does not configure authentication for incoming MCP connections. Anyone who can reach the tunnel address may be able to call the server's tools, including tools that can post comments or send Telegram messages if those features have been configured. Use tunnels only for trusted, temporary testing; do not treat an unguessable tunnel URL as access control. Stop the tunnel when it is no longer needed, and do not share the URL publicly.

The settings page listens on localhost only and is not exposed through the tunnel. Haraj credentials, session tokens, and Telegram details are stored in an unencrypted file in the user's home directory; do not share or commit it. Remove the values manually from that file if you want to delete them. Settings are not exposed as AI tool inputs, but MCP tools can use the configured account to perform their actions.
