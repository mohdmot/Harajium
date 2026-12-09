from collections.abc import Callable, Mapping
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit

from flask import (
    Flask,
    Response,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
)


_FIELD_LIMITS = {
    "haraj_phone": 256,
    "haraj_password": 1024,
    "telegram_bot_token": 512,
    "telegram_chat_id": 128,
}


def create_settings_app(
    get_status: Callable[[], Mapping[str, bool]],
    save_settings: Callable[[dict[str, str]], str],
    *,
    host: str,
    port: int,
) -> Flask:
    project_dir = Path(__file__).resolve().parent
    app = Flask(
        __name__,
        template_folder=str(project_dir / "templates"),
        static_folder=str(project_dir / "static"),
        static_url_path="/static",
    )
    app.config["TEMPLATES_AUTO_RELOAD"] = True
    app.config["MAX_CONTENT_LENGTH"] = 16_384
    configured_host = host.lower()

    def is_allowed_local_host(value: str, *, is_origin: bool = False) -> bool:
        try:
            parsed = urlsplit(value if is_origin else f"//{value}")
            hostname = parsed.hostname
            parsed_port = parsed.port
        except ValueError:
            return False

        if hostname is None or parsed_port != port:
            return False
        if is_origin and (
            parsed.scheme != "http"
            or parsed.username
            or parsed.password
            or parsed.path not in ("", "/")
            or parsed.query
            or parsed.fragment
        ):
            return False
        if hostname.lower() == configured_host or hostname.lower() == "localhost":
            return True
        try:
            return ip_address(hostname).is_loopback
        except ValueError:
            return False

    def is_loopback_address(value: str | None) -> bool:
        if value is None:
            return False
        try:
            address = ip_address(value)
        except ValueError:
            return False
        return address.is_loopback or (
            address.version == 6
            and address.ipv4_mapped is not None
            and address.ipv4_mapped.is_loopback
        )

    @app.before_request
    def enforce_local_origin() -> None:
        if not is_allowed_local_host(request.host):
            abort(403)
        origin = request.headers.get("Origin")
        loopback_request = is_loopback_address(request.remote_addr)
        local_origin = origin is not None and (
            is_allowed_local_host(origin, is_origin=True)
            or (origin == "null" and loopback_request)
        )
        if origin is not None and not local_origin:
            current_app.logger.warning(
                "Rejected local settings request with unexpected Origin %r.",
                origin,
            )
            abort(403)
        if not loopback_request and not local_origin:
            current_app.logger.warning(
                "Rejected local settings request from non-loopback address %r.",
                request.remote_addr,
            )
            abort(403)

    @app.after_request
    def add_security_headers(response: Response) -> Response:
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self'; "
            "style-src 'self' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "script-src 'self'; form-action 'self'; frame-ancestors 'none'; "
            "base-uri 'none'; object-src 'none'"
        )
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    def render_settings_page(
        *,
        message: str | None = None,
        error: str | None = None,
        status_code: int = 200,
    ) -> tuple[str, int]:
        return (
            render_template(
                "settings.html",
                status=get_status(),
                message=message,
                error=error,
                mcp_url="http://127.0.0.1:8000/mcp",
            ),
            status_code,
        )

    @app.get("/")
    def index() -> tuple[str, int]:
        return render_settings_page(message=request.args.get("message"))

    @app.post("/save")
    def save() -> tuple[str, int] | Response:
        values = {key: request.form.get(key, "") for key in _FIELD_LIMITS}
        if any(len(values[key]) > limit for key, limit in _FIELD_LIMITS.items()):
            return render_settings_page(
                error="تجاوز أحد الحقول الحد المسموح. راجع البيانات وحاول مرة أخرى.",
                status_code=400,
            )

        try:
            message = save_settings(values)
        except OSError:
            current_app.logger.exception("Could not save local Harajium settings.")
            return render_settings_page(
                error="تعذّر حفظ الإعدادات محليًا. راجع صلاحيات مجلد المستخدم ثم أعد المحاولة.",
                status_code=500,
            )
        return redirect(url_for("index", message=message), code=303)

    return app
