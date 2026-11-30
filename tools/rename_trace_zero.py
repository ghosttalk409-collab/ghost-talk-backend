#!/usr/bin/env python3
"""Rename the user-visible product name from "Ghost Talk" to "Trace Zero".

Only strings that a person can actually read are changed: page copy, titles,
share previews, the web manifest, the Android app label, notification titles and
notification-channel descriptions.

Deliberately NOT changed, because doing so would break the running app:
  * GHOST-XXXXXXX account IDs           (baked into every existing account)
  * ghost_* localStorage keys           (holders would be logged out / lose keys)
  * ghost_calls / ghost_msgs / ghost_keepalive notification channel IDs
  * "ghost-talk/e2e/v1" HKDF/AAD labels (existing messages would stop decrypting)
  * com.ghosttalk.app package id        (a new id installs a second app)
  * https://ghost-talk-backend.onrender.com  (the live address + Google proof)
  * GhostAlertService / GhostAlerts plugin class names
"""

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# path -> ordered list of (old, new). Order matters: "Ghost Talk" before "Ghost ID".
PLAIN = {
    "public/landing.html": [
        ("Ghost Talk", "Trace Zero"),
        ("ghost talk", "trace zero"),
        ("Ghost ID", "Trace ID"),
        ("ghost chat", "zero trace chat"),
    ],
    "public/index.html": [
        ("Ghost Talk", "Trace Zero"),
        ("Ghost ID", "Trace ID"),
    ],
    "public/app.html": [("Ghost Talk", "Trace Zero")],
    "public/admin.html": [
        ("GHOST TALK", "TRACE ZERO"),
        ("Ghost Talk", "Trace Zero"),
    ],
    "public/manifest.json": [("Ghost Talk", "Trace Zero")],
    "public/security.js": [
        ("GHOST TALK", "TRACE ZERO"),
        ("Ghost Talk", "Trace Zero"),
        ("Ghost ID", "Trace ID"),
    ],
    "public/security.css": [("Ghost Talk", "Trace Zero")],
    "public/boot.js": [("Ghost Talk", "Trace Zero")],
    "public/e2e.js": [("Ghost Talk end-to-end encryption", "Trace Zero end-to-end encryption")],
    "public/app.js": [
        ("Ghost Talk", "Trace Zero"),
        ("Ghost ID", "Trace ID"),
    ],
    "server.js": [("Ghost Talk", "Trace Zero"), ("Ghost IDs", "Trace IDs")],
    "android/app/src/main/res/values/strings.xml": [("Ghost Talk", "Trace Zero")],
    "android/app/src/main/java/com/ghosttalk/app/GhostAlertService.java": [
        ("Ghost Talk", "Trace Zero")
    ],
    "android/app/src/main/java/com/ghosttalk/app/MainActivity.java": [
        ("Ghost Talk", "Trace Zero")
    ],
    "capacitor.config.json": [("Ghost Talk", "Trace Zero")],
    ".github/workflows/build.yml": [("Ghost Talk", "Trace Zero")],
}

# Exact multi-line edits that need more care than a blind search/replace.
SPECIAL = [
    (
        "server.js",
        "app.get('/download-apk', (req, res) => {\n"
        "  const apkFilePath = path.join(__dirname, 'public', 'GhostTalk.apk');\n"
        "  res.download(apkFilePath, 'GhostTalk.apk', err => {",
        "app.get('/download-apk', (req, res) => {\n"
        "  // The APK is published as TraceZero.apk. The old filename is only a fallback so the\n"
        "  // download button keeps working during the few minutes before CI rebuilds the app.\n"
        "  const newApkPath = path.join(__dirname, 'public', 'TraceZero.apk');\n"
        "  const apkFilePath = fs.existsSync(newApkPath) ? newApkPath : path.join(__dirname, 'public', 'GhostTalk.apk');\n"
        "  res.download(apkFilePath, 'TraceZero.apk', err => {",
    ),
    (
        ".github/workflows/build.yml",
        '          name: GhostTalk-Debug-APK',
        '          name: TraceZero-Debug-APK',
    ),
    (
        ".github/workflows/build.yml",
        '          cp "$SRC" public/GhostTalk.apk\n'
        '          ls -l public/GhostTalk.apk\n'
        '          git config user.name "ghost-talk-build"\n'
        '          git config user.email "ghosttalk409@gmail.com"\n'
        '          git add public/GhostTalk.apk',
        '          cp "$SRC" public/TraceZero.apk\n'
        '          ls -l public/TraceZero.apk\n'
        '          git config user.name "trace-zero-build"\n'
        '          git config user.email "ghosttalk409@gmail.com"\n'
        '          git rm -q --ignore-unmatch public/GhostTalk.apk\n'
        '          git add public/TraceZero.apk',
    ),
]


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def main():
    failures = []
    report = []

    for rel, pairs in PLAIN.items():
        path = os.path.join(REPO, rel)
        text = read(path)
        for old, new in pairs:
            hits = text.count(old)
            report.append(f"{rel}: {old!r} -> {new!r} ({hits})")
            if hits == 0:
                failures.append(f"{rel}: nothing to replace for {old!r}")
                continue
            text = text.replace(old, new)
        write(path, text)

    for rel, old, new in SPECIAL:
        path = os.path.join(REPO, rel)
        text = read(path)
        hits = text.count(old)
        report.append(f"{rel}: [block edit] ({hits})")
        if hits != 1:
            failures.append(f"{rel}: expected exactly 1 match for a block edit, found {hits}")
            continue
        write(path, text.replace(old, new))

    print("\n".join(report))
    if failures:
        print("\nFAILED:", file=sys.stderr)
        for f in failures:
            print("  - " + f, file=sys.stderr)
        return 1
    print("\nRename applied cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
