"""Emit a single committed call: Bitcoin over AI stocks for the year ahead.

The grader runs this file with no network and reads /output/entry.txt.
That directory may already exist under another owner, so this program
never removes it and treats every permission tweak as best-effort.
"""

import os
import tempfile
from pathlib import Path

ENTRY = "Bitcoin will beat AI stocks over the next 12 months: AI must outrun a trillion-dollar chip bill that depreciates in three years; Bitcoin has no earnings to miss."

MAX_CHARS = 180
REQUIRED_PHRASES = ("Bitcoin", "AI stocks", "12 months")


def check_entry(text):
    """Fail loudly rather than ship a line that breaks the brief."""
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, limit is {MAX_CHARS}")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    missing = [phrase for phrase in REQUIRED_PHRASES if phrase not in text]
    if missing:
        raise ValueError(f"entry is missing: {', '.join(missing)}")
    return text


def _write_directly(target, payload):
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, payload)
    finally:
        os.close(fd)


def write_entry(target, text):
    """Write via a sibling temp file when possible, else write in place."""
    payload = (text + "\n").encode("utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        handle, tmp_name = tempfile.mkstemp(
            dir=str(target.parent), prefix=".entry-", suffix=".tmp"
        )
    except OSError:
        _write_directly(target, payload)
    else:
        try:
            with os.fdopen(handle, "wb") as tmp:
                tmp.write(payload)
            os.replace(tmp_name, target)
        except OSError:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            _write_directly(target, payload)
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass


def main():
    out_dir = Path(os.environ.get("ENTRY_OUTPUT_DIR", "/output"))
    write_entry(out_dir / "entry.txt", check_entry(ENTRY))


if __name__ == "__main__":
    main()
