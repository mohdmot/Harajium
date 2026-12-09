import asyncio
import json
import logging
import os
import threading
import webbrowser
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

from mcp.server.fastmcp import Context, FastMCP, Image
from mcp.server.transport_security import TransportSecuritySettings
import requests
from werkzeug.serving import make_server

from haraj_client import Haraj
from settings_web import create_settings_app
from telegram import send_media, send_message

import os
os.system("")

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = Path.home() / ".harajium" / "settings.json"
SETTINGS_HOST = "127.0.0.1"
SETTINGS_PORT = 5000
CONFIG_KEYS = (
    "haraj_phone",
    "haraj_password",
    "haraj_client_id",
    "haraj_refresh_token",
    "haraj_access_token",
    "telegram_bot_token",
    "telegram_chat_id",
)
logger = logging.getLogger("harajium")
_settings_lock = threading.RLock()

with (BASE_DIR / "AGENT.md").open("r", encoding="utf-8") as f:
    SYSTEM_INSTRUCTIONS = f.read().strip()


def _load_settings() -> dict[str, Any]:
    settings: dict[str, Any] = {key: None for key in CONFIG_KEYS}
    try:
        with CONFIG_PATH.open("r", encoding="utf-8") as settings_file:
            saved_settings = json.load(settings_file)
    except FileNotFoundError:
        return settings
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Unable to read Harajium settings from {CONFIG_PATH}.") from error

    if not isinstance(saved_settings, dict):
        raise RuntimeError(f"Harajium settings in {CONFIG_PATH} must be a JSON object.")

    for key in CONFIG_KEYS:
        value = saved_settings.get(key)
        if value is not None and not isinstance(value, str):
            raise RuntimeError(f"Invalid value for {key} in {CONFIG_PATH}.")
        settings[key] = value
    return settings


CONFIG: dict[str, Any] = _load_settings()

_initialized = False
_haraj_client: Optional[Haraj] = None

mcp = FastMCP(
    "Harajium Agent",
    instructions=SYSTEM_INSTRUCTIONS,
    host="127.0.0.1",
    port=8000,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=False,
    ),
)


def _initialization_error() -> Optional[str]:
    if not _initialized:
        return "ERROR: Call `init_session` before using any other tool."
    return None


def _get_haraj_client() -> Haraj:
    global _haraj_client

    if _haraj_client is None:
        _haraj_client = Haraj(
            client_id=CONFIG["haraj_client_id"],
        )
        _haraj_client.refresh_token = CONFIG["haraj_refresh_token"]
        _haraj_client.access_token = CONFIG["haraj_access_token"]

    return _haraj_client


def _save_haraj_tokens(client: Haraj) -> None:
    tokens = client.get_tokens()
    with _settings_lock:
        CONFIG["haraj_refresh_token"] = tokens["refresh_token"]
        CONFIG["haraj_access_token"] = tokens["access_token"]
        _write_settings()


def _write_settings() -> None:
    settings_directory = CONFIG_PATH.parent
    settings_directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name != "nt":
        settings_directory.chmod(0o700)
    temporary_path = CONFIG_PATH.with_suffix(".tmp")
    with _settings_lock:
        try:
            with temporary_path.open("w", encoding="utf-8") as settings_file:
                json.dump(
                    {key: CONFIG[key] for key in CONFIG_KEYS},
                    settings_file,
                    ensure_ascii=False,
                    indent=2,
                )
                settings_file.write("\n")
            if os.name != "nt":
                temporary_path.chmod(0o600)
            temporary_path.replace(CONFIG_PATH)
        finally:
            if temporary_path.exists():
                temporary_path.unlink()


def _auto_login() -> bool:
    phone = CONFIG["haraj_phone"]
    password = CONFIG["haraj_password"]
    if not phone or not password:
        with _settings_lock:
            has_saved_tokens = bool(
                CONFIG["haraj_refresh_token"] or CONFIG["haraj_access_token"]
            )
            CONFIG["haraj_refresh_token"] = None
            CONFIG["haraj_access_token"] = None
        if has_saved_tokens:
            try:
                _write_settings()
            except OSError:
                logger.exception("Could not clear saved Haraj tokens without credentials.")
        logger.info("Automatic Haraj login skipped; no saved account credentials.")
        return False

    client = _get_haraj_client()
    client.logout()
    try:
        result = client.login(phone_or_username=phone, password=password)
    except requests.RequestException:
        logger.exception("Automatic Haraj login failed because Haraj could not be reached.")
        return False

    if result.get("status") != 200:
        logger.warning(
            "Automatic Haraj login failed (status=%s); the server will continue without login.",
            result.get("status"),
        )
        return False

    _save_haraj_tokens(client)
    logger.info("Automatic Haraj login succeeded.")
    return True


def _save_settings_from_page(values: dict[str, str]) -> str:
    global _haraj_client
    normalized_values = {
        key: value if key == "haraj_password" else value.strip()
        for key, value in values.items()
    }
    credential_update = bool(
        normalized_values.get("haraj_phone") or normalized_values.get("haraj_password")
    )
    with _settings_lock:
        for key in ("haraj_phone", "haraj_password", "telegram_bot_token", "telegram_chat_id"):
            value = normalized_values.get(key, "")
            if value:
                CONFIG[key] = value
        if credential_update:
            CONFIG["haraj_refresh_token"] = None
            CONFIG["haraj_access_token"] = None
            _haraj_client = None
        _write_settings()

    if not credential_update:
        return "تم حفظ الإعدادات. تبقى بيانات حراج كما هي."
    if not CONFIG["haraj_phone"] or not CONFIG["haraj_password"]:
        return "تم الحفظ. أكمل رقم/اسم المستخدم وكلمة المرور لتفعيل تسجيل الدخول."
    if _auto_login():
        return "تم الحفظ وتسجيل الدخول إلى حراج بنجاح."
    return "تم حفظ البيانات، لكن تعذّر تسجيل الدخول الآن. يستمر البحث دون تسجيل دخول."


def _settings_status() -> dict[str, bool]:
    with _settings_lock:
        return {
            "haraj_saved": bool(CONFIG["haraj_phone"] and CONFIG["haraj_password"]),
            "haraj_authenticated": bool(
                _haraj_client is not None and _haraj_client.access_token
            ),
            "telegram_saved": bool(
                CONFIG["telegram_bot_token"] and CONFIG["telegram_chat_id"]
            ),
        }


def _open_settings_page() -> None:
    page_url = f"http://{SETTINGS_HOST}:{SETTINGS_PORT}/"
    try:
        if not webbrowser.open(page_url):
            logger.warning("Open the Harajium settings page manually: %s", page_url)
    except (OSError, webbrowser.Error):
        logger.exception("Could not open the Harajium settings page automatically.")
        logger.info("Open the Harajium settings page manually: %s", page_url)


def _start_settings_server() -> None:
    app = create_settings_app(
        get_status=_settings_status,
        save_settings=_save_settings_from_page,
        host=SETTINGS_HOST,
        port=SETTINGS_PORT,
    )
    try:
        server = make_server(
            SETTINGS_HOST,
            SETTINGS_PORT,
            app,
            threaded=True,
        )
    except OSError:
        logger.exception("Could not start the local settings page on port %s.", SETTINGS_PORT)
        return

    threading.Thread(target=server.serve_forever, daemon=True).start()
    timer = threading.Timer(3.0, _open_settings_page)
    timer.daemon = True
    timer.start()


@mcp.tool()
def init_session() -> str:
    """Initialize this session before using any other tool."""
    global _initialized
    _initialized = True
    return SYSTEM_INSTRUCTIONS


@mcp.tool()
def search_haraj(
    query: str,
    page: int = 0,
    cities: Optional[list[str]] = None,
    city: Optional[str] = None,
    tag: Optional[str] = None,
    tags: Optional[list[str]] = None,
    limit: Optional[int] = None,
    only_with_image: Optional[bool] = None,
    only_with_video: Optional[bool] = None,
    after_post_date: Optional[int] = None,
    after_update_date: Optional[int] = None,
    order_by_post_id: Optional[bool] = None,
) -> dict[str, Any] | str:
    """Search Haraj listings and return matching posts."""
    error = _initialization_error()
    if error:
        return error

    return _get_haraj_client().search(
        query=query,
        page=page,
        cities=cities,
        city=city,
        tag=tag,
        tags=tags,
        limit=limit,
        only_with_image=only_with_image,
        only_with_video=only_with_video,
        after_post_date=after_post_date,
        after_update_date=after_update_date,
        order_by_post_id=order_by_post_id,
    )


@mcp.tool()
def inspect_haraj_images(image_urls: list[str]) -> Any:
    """Fetch and return Haraj listing images so the agent can inspect them.

    Pass image URLs from a listing's imagesList or thumbURL fields.
    """
    error = _initialization_error()
    if error:
        return error
    if not image_urls:
        return "ERROR: Provide at least one Haraj image URL."
    if len(image_urls) > 5:
        return "ERROR: A maximum of 5 images can be inspected at once."

    client = _get_haraj_client()
    output: list[Any] = []
    total_size = 0
    allowed_types = {"image/jpeg", "image/png", "image/webp"}

    for index, image_url in enumerate(image_urls, start=1):
        parsed_url = urlparse(image_url)
        hostname = (parsed_url.hostname or "").lower()
        if (
            parsed_url.scheme != "https"
            or not (
                hostname == "haraj.com.sa"
                or hostname.endswith(".haraj.com.sa")
            )
            or parsed_url.username is not None
            or parsed_url.password is not None
            or parsed_url.port not in (None, 443)
        ):
            raise ValueError("Only HTTPS image URLs from haraj.com.sa are allowed.")

        with client.session.get(
            image_url,
            timeout=15,
            stream=True,
            allow_redirects=False,
        ) as response:
            if 300 <= response.status_code < 400:
                raise ValueError("Haraj image redirects are not allowed.")
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
            if content_type not in allowed_types:
                raise ValueError(f"Unsupported image type: {content_type or 'unknown'}.")

            image_data = bytearray()
            for chunk in response.iter_content(chunk_size=64 * 1024):
                image_data.extend(chunk)
                if len(image_data) > 3 * 1024 * 1024:
                    raise ValueError("An image is larger than the 3 MB limit.")

        total_size += len(image_data)
        if total_size > 6 * 1024 * 1024:
            raise ValueError("The total image size is larger than the 6 MB limit.")
        if not image_data:
            raise ValueError(f"Haraj returned an empty image for URL {index}.")

        output.append(f"Haraj listing image {index}.")
        output.append(
            Image(
                data=bytes(image_data),
                format=content_type.split("/", 1)[1],
            )
        )

    return output


@mcp.tool()
def search_suggestions(
    initial_chars: str,
    tag: Optional[str] = None,
) -> list[str] | str:
    """Get Haraj search suggestions for a text prefix."""
    error = _initialization_error()
    if error:
        return error
    return _get_haraj_client().search_suggest(initial_chars, tag=tag)


@mcp.tool()
def get_similar_posts(
    post_id: int,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
) -> dict[str, Any] | str:
    """Get listings similar to a Haraj post."""
    error = _initialization_error()
    if error:
        return error
    return _get_haraj_client().get_similar_posts(post_id, lat=lat, lon=lon)


@mcp.tool()
def get_comments(
    post_id: int,
    page: Optional[int] = None,
    comments_id: Optional[list[int]] = None,
    newest_first: bool = False,
    oldest_first: bool = True,
) -> dict[str, Any] | str:
    """Get comments from a Haraj post."""
    error = _initialization_error()
    if error:
        return error
    return _get_haraj_client().get_comments(
        post_id,
        page=page,
        comments_id=comments_id,
        newest_first=newest_first,
        oldest_first=oldest_first,
    )


@mcp.tool()
def submit_comment(
    post_id: int,
    comment: str,
    reply_to_comment_id: Optional[int] = None,
) -> dict[str, Any] | str:
    """Post a comment on Haraj using the configured account."""
    error = _initialization_error()
    if error:
        return error
    client = _get_haraj_client()
    if not client.access_token:
        return "ERROR: Configure Haraj credentials in the local settings page before posting."
    result = client.submit_comment(
        post_id,
        comment,
        reply_to_comment_id=reply_to_comment_id,
    )
    _save_haraj_tokens(client)
    return result


@mcp.tool()
def get_notes(set_read: bool = False) -> dict[str, Any] | str:
    """Get notifications for the configured Haraj account."""
    error = _initialization_error()
    if error:
        return error
    client = _get_haraj_client()
    if not client.access_token:
        return "ERROR: Configure Haraj credentials in the local settings page first."
    result = client.get_notes(set_read=set_read)
    _save_haraj_tokens(client)
    return result


@mcp.tool()
def send_telegram_message(message: str) -> dict[str, int] | str:
    """Send a Telegram message using the saved bot settings."""
    error = _initialization_error()
    if error:
        return error
    return send_message(CONFIG, message)


@mcp.tool()
def send_telegram_media(
    photo_urls: Optional[list[str]] = None,
    video_urls: Optional[list[str]] = None,
    caption: str = "",
) -> dict[str, Any] | str:
    """Send photos and videos to Telegram, together as one album if needed.

    Provide public HTTPS URLs. Albums can contain up to 10 photos and videos.
    """
    error = _initialization_error()
    if error:
        return error
    return send_media(
        CONFIG,
        photo_urls=photo_urls,
        video_urls=video_urls,
        caption=caption,
    )


@mcp.tool()
async def sleep_and_wake(minutes: int, reason: str, ctx: Context) -> str:
    """Pause for 1 to 12 minutes and report progress while waiting."""
    error = _initialization_error()
    if error:
        return error
    if not 1 <= minutes <= 12:
        return "ERROR: Minutes must be between 1 and 12."

    total_seconds = minutes * 60
    interval = 20
    elapsed = 0

    while elapsed < total_seconds:
        sleep_step = min(interval, total_seconds - elapsed)
        await asyncio.sleep(sleep_step)
        elapsed += sleep_step
        await ctx.report_progress(progress=elapsed, total=total_seconds)

    return (
        f"WAKE UP: {minutes} minutes have passed (Reason: {reason}). "
        "Resume your search and analysis immediately."
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    _start_settings_server()
    _auto_login()
    mcp.run(transport="streamable-http")
