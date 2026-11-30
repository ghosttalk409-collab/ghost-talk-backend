#!/usr/bin/env python3
"""Point every absolute web address at the new Trace Zero address.

Only the host name changes. The public pages already talk to whatever host they
were loaded from, so the website keeps working on either address; the fixed
address is only what the Android app dials and what the sitemap and the share
metadata advertise.
"""

import pathlib
import sys

OLD = "https://ghost-talk-backend.onrender.com"
NEW = "https://trace-zero.onrender.com"

# path -> number of occurrences expected in the incoming file
EXPECTED = {
    "public/app.js": 1,
    "public/robots.txt": 1,
    "public/sitemap.xml": 2,
    "public/landing.html": 3,
}

# spot checks after rewriting
MUST_CONTAIN = {
    "public/app.js": [f"const BACKEND_URL = '{NEW}';"] ,
    "public/robots.txt": [f"Sitemap: {NEW}/sitemap.xml"],
    "public/sitemap.xml": [f"<loc>{NEW}/</loc>", f"<loc>{NEW}/app</loc>"],
    "public/landing.html": [
        f'<link rel="canonical" href="{NEW}/">',
        f'<meta property="og:url" content="{NEW}/">',
        f'"url": "{NEW}/",',
    ],
}

root = pathlib.Path(__file__).resolve().parent.parent
failures = []

for rel, expected in EXPECTED.items():
    path = root / rel
    if not path.is_file():
        failures.append(f"{rel}: missing")
        continue
    text = path.read_text(encoding="utf-8")
    old_count = text.count(OLD)
    new_count = text.count(NEW)
    if old_count == 0 and new_count == expected:
        print(f"{rel}: already on the new address, nothing to do")
    elif old_count == expected:
        text = text.replace(OLD, NEW)
        path.write_text(text, encoding="utf-8")
        print(f"{rel}: {old_count} address(es) updated")
    else:
        failures.append(f"{rel}: found {old_count} old and {new_count} new addresses, expected {expected}")
        continue
    for needle in MUST_CONTAIN[rel]:
        if needle not in path.read_text(encoding="utf-8"):
            failures.append(f"{rel}: expected text missing after update -> {needle}")

# nothing else in the shipped code should still advertise the old address
for path in list(root.glob("public/**/*")) + [root / "server.js"]:
    if not path.is_file() or path.suffix in {".apk", ".png", ".jpg", ".ico", ".woff", ".woff2", ".mp4"}:
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    if OLD in text:
        failures.append(f"{path.relative_to(root)}: still contains {OLD}")

if failures:
    print("\nFAILED:", file=sys.stderr)
    for f in failures:
        print(f"  - {f}", file=sys.stderr)
    sys.exit(1)

print("\nAll absolute addresses point at", NEW)
