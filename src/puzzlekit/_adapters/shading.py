"""URL transport and pzpr-trace compression helpers."""
import base64
import re
import zlib
from urllib.parse import unquote, urlsplit


def puzzle_path(source):
    """Extract a path, preserving '+' in puzzle data and rejecting unknown options."""
    raw = source.strip()
    parsed = urlsplit(raw)
    if parsed.scheme and parsed.scheme not in ("http", "https"):
        raise ValueError("unsupported URL scheme")
    query = parsed.query if (parsed.scheme or raw.startswith("?") or "?" in raw) else ""
    chunks = query.split("&") if query else [parsed.path.lstrip("/")]
    path = None
    for chunk in chunks:
        if not chunk:
            continue
        if chunk.startswith("p="):
            value = chunk[2:]
        elif re.match(r"^[a-zA-Z][a-zA-Z0-9_-]*/", chunk) or "=" not in chunk:
            value = chunk
        elif chunk.split("=", 1)[0] in ("state", "trace"):
            continue
        else:
            raise ValueError("unsupported URL parameter: " + chunk.split("=", 1)[0])
        if path is not None:
            raise ValueError("more than one puzzle path")
        # Hitori's legacy '?' clue is a literal '%', which can be followed by
        # two hexadecimal digits. Decoding it as a URL escape changes the grid.
        if value.lstrip("/").startswith("hitori/"):
            path = value.lstrip("/")
        else:
            path = unquote(value).lstrip("/")
    if path is None:
        raise ValueError("missing puzzle path")
    return path



def compress_state(file_text):
    compressor = zlib.compressobj(level=9, wbits=-15)
    payload = compressor.compress(file_text.encode("utf-8")) + compressor.flush()
    return base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
