"""Photos out of the JSON.

Accounts, listings, orders and chat keep their photos inside the JSON as
base64 text, so one answer can weigh megabytes. A client that asks for it gets
a short reference in place of each photo and fetches the picture separately,
once, by that reference. Nothing changes in what is stored: a reference sent
back is turned into the photo again before the request is handled.
"""
import base64
import binascii
import hashlib
import os
import re
from pathlib import Path

PREFIX = 'photo:'
MIN = 256                       # shorter text is never a photo
MAX_REFS = 64                   # in one request
_START = re.compile(r'(?:data:image/[a-z+.-]+;base64,)?(/9j/|iVBORw0KGgo|UklGR|R0lGOD)')
_REF = re.compile(PREFIX + r'([0-9a-f]{64})\Z')
_TYPES = ((b'\xff\xd8', 'image/jpeg'), (b'\x89PNG', 'image/png'), (b'RIFF', 'image/webp'), (b'GIF8', 'image/gif'))


class Missing(ValueError):
    pass


def _file(folder, name):
    return Path(folder) / 'photos' / name[:2] / name


def _walk(value, change):
    if isinstance(value, str):
        return change(value)
    if isinstance(value, list):
        return [_walk(v, change) for v in value]
    if isinstance(value, dict):
        return {k: _walk(v, change) for k, v in value.items()}
    return value


def outline(folder, body):
    """The body with a reference in place of every photo."""
    def change(text):
        if len(text) < MIN or not _START.match(text):
            return text
        name = hashlib.sha256(text.encode('utf-8', 'surrogatepass')).hexdigest()
        target = _file(folder, name)
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            draft = target.with_name(f'{name}.{os.getpid()}.tmp')
            draft.write_text(text, encoding='ascii', errors='strict')
            os.replace(draft, target)
        return PREFIX + name
    try:
        return _walk(body, change)
    except (OSError, UnicodeError):
        return body             # the photos stay inside rather than the answer failing


def inline(folder, body):
    """The body with every reference turned back into its photo."""
    seen = [0]
    def change(text):
        found = _REF.match(text) if len(text) == len(PREFIX) + 64 else None
        if not found:
            return text
        seen[0] += 1
        if seen[0] > MAX_REFS:
            raise Missing('too many')
        try:
            return _file(folder, found.group(1)).read_text(encoding='ascii')
        except OSError:
            raise Missing(found.group(1))
    return _walk(body, change)


def picture(folder, name):
    """The bytes and media type of a stored photo, or None."""
    if not re.fullmatch(r'[0-9a-f]{64}', name):
        return None
    try:
        text = _file(folder, name).read_text(encoding='ascii')
        raw = base64.b64decode(text.split(',', 1)[1] if text.startswith('data:') else text)
    except (OSError, ValueError, binascii.Error, IndexError):
        return None
    kind = next((t for magic, t in _TYPES if raw.startswith(magic)), None)
    return (raw, kind) if kind else None
