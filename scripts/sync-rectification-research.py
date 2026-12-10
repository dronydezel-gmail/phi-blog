#!/usr/bin/env python3
"""Copy the rectification research summary from the ratify project into the blog.

Published as an unlisted, self-contained page (not a blog post):

    /rectification-research/   what was tested on 377 charts with recorded birth times, and the results

The page names no person from the test charts. Keep it that way: ten of those people are the
anonymised cases of the blind challenge at /rectification-challenge/.

To update after editing the page:

    cd /Users/bv/projects/my/phi/web
    python3 scripts/sync-rectification-research.py            # copy + add noindex
    python3 scripts/sync-rectification-research.py --deploy   # same, then git commit + push (Vercel redeploys)
"""
import re
import subprocess
import sys
from pathlib import Path

SRC = Path("/Users/bv/projects/my/ratify/out/research_summary/research_summary.html")
WEB = Path(__file__).resolve().parent.parent
DEST = WEB / "public" / "rectification-research" / "index.html"
NOINDEX = '<meta name="robots" content="noindex, nofollow">\n'


def main() -> None:
    html = SRC.read_text(encoding="utf-8")
    # the description tag written for a claude.ai copy of the page is not needed here
    html = re.sub(r'<meta name="claude:search"[^>]*>\n', "", html)
    if 'name="robots"' not in html:
        if "<head>\n" not in html:
            sys.exit(f"{SRC.name}: no <head> line to insert the noindex tag after")
        html = html.replace("<head>\n", "<head>\n" + NOINDEX, 1)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(html, encoding="utf-8")
    print(f"{SRC.name} -> public/rectification-research/index.html ({len(html):,} bytes)")

    if "--deploy" in sys.argv:
        run = lambda *cmd: subprocess.run(cmd, cwd=WEB, check=True)
        run("git", "add", "public/rectification-research", "scripts/sync-rectification-research.py")
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=WEB).returncode == 0:
            print("No changes to deploy.")
            return
        run("git", "commit", "-m", "Update rectification research summary")
        run("git", "push")
        print("Pushed; Vercel will redeploy in a minute or two.")


if __name__ == "__main__":
    main()
