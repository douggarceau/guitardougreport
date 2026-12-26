"""Prepare the shared Seattle template for the backup Pages mount."""
import json
import os
from pathlib import Path
import re
import shutil
import sys

root = Path(sys.argv[1])
domain = os.environ.get("MIRROR_DOMAIN", "").strip()
cname = root / "CNAME"
if domain:
    cname.write_text(domain + "\n", encoding="utf-8")
else:
    cname.unlink(missing_ok=True)

for directory in (".github", ".git"):
    shutil.rmtree(root / directory, ignore_errors=True)

if not domain:
    # Root-relative local URLs need to stay within GitHub Project Pages.
    asset = re.compile(
        r"""(?<!\+)(["'])/(app/|accounts/|data/|img/|independent-media/|lib/|snd/|s/|standards/|"""
        r"""[\w.-]+\.(?:js|css|xml|html)\b|[?#])"""
    )
    paths = [
        *root.rglob("*.html"), *root.glob("*.js"), *root.glob("*.css")
    ]
    prefix = "/" + os.environ.get("GITHUB_REPOSITORY", "guitardougreport").split("/")[-1] + "/"
    for path in paths:
        text = path.read_text(encoding="utf-8")
        updated = asset.sub(lambda match: match[1] + prefix + match[2], text)
        if path.name == "sw.js":
            updated = updated.replace("'/'", "self.registration.scope")
        if updated != text:
            path.write_text(updated, encoding="utf-8")

    manifest_path = root / "manifest.webmanifest"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for key in ("id", "start_url", "scope"):
        manifest[key] = "./" + manifest[key].lstrip("/")
    for icon in manifest["icons"]:
        icon["src"] = "./" + icon["src"].lstrip("/")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
