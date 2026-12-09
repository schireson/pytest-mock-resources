from typing import Optional, Union
from urllib.parse import quote


def render_url(
    scheme: str,
    host: str,
    port: int,
    database: Union[str, int],
    username: Optional[str] = None,
    password: Optional[str] = None,
) -> str:
    """Render a `scheme://[user[:password]@]host:port/database` URL, percent-encoding credentials."""
    auth = ""
    if username is not None:
        auth = quote(username, safe="")
        if password is not None:
            auth += ":" + quote(password, safe="")
        auth += "@"
    elif password is not None:
        auth = ":" + quote(password, safe="") + "@"

    return f"{scheme}://{auth}{host}:{port}/{database}"
