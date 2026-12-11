"""Netlify build step: copy ONLY the public web files into public/ (Netlify publishes that folder).

Why (2026-12-11): deploys of the whole repo folder put /social/ on the web, including the HHHH Page
token, which `_redirects` hid only for the exact lowercase path (/SOCIAL/... served it). This build
copies the site and nothing else: no social/, no dotfiles except _redirects, no .py/.md, no config.
Runs on Netlify for every hook-triggered build (see netlify.toml and .github/workflows/publish.yml).
"""
import re, shutil, sys
from pathlib import Path

root = Path(__file__).resolve().parent
out = root / "public"
SKIP_DIRS = {"social", "public", ".git", ".github", ".impeccable", ".netlify", "__pycache__", "node_modules"}
SKIP_FILES = {"netlify.toml", "build_public.py", ".gitignore"}
SECRET = re.compile(r"(token|secret|credential|api_config|\.env|password|cookies)", re.I)

shutil.rmtree(out, ignore_errors=True)
out.mkdir()
copied = []
for p in sorted(root.rglob("*")):
    rel = p.relative_to(root)
    if not p.is_file() or rel.parts[0] in SKIP_DIRS or p.name in SKIP_FILES:
        continue
    if any(part.startswith(".") for part in rel.parts) and p.name != "_redirects":
        continue
    if p.suffix in (".py", ".pyc", ".md"):
        continue
    if SECRET.search(rel.as_posix()):
        sys.exit(f"REFUSED secret-looking file in the site: {rel}")
    dest = out / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, dest)
    copied.append(rel.as_posix())
if "index.html" not in copied:
    sys.exit("REFUSED no index.html")
print(f"public/: {len(copied)} files; top level: {sorted({c.split('/')[0] for c in copied})}")
