#!/usr/bin/env python3
"""Copy the blind rectification challenge page from the ratify project into the blog.

Published as unlisted, self-contained pages (not blog posts):

    /rectification-challenge/      instructions for astrologers taking part in the blind challenge
    /rectification-challenge/t1/   the first tester's ten case sheets and answer sheet

Each tester keeps their own page: a new tester gets a new file and a new entry in PAGES.
Only the files named in PAGES are copied. The answer key and the scripts that build the case
sheets stay in the ratify project and must never be copied here.

To update after editing or rebuilding a page:

    cd /Users/bv/projects/my/phi/web
    python3 scripts/sync-rectification.py            # copy + add noindex
    python3 scripts/sync-rectification.py --deploy   # same, then git commit + push (Vercel redeploys)
"""
import re
import subprocess
import sys
from pathlib import Path

SRC = Path("/Users/bv/projects/my/ratify/out/challenge")
WEB = Path(__file__).resolve().parent.parent
DEST = WEB / "public" / "rectification-challenge"
PAGES = {
    "participant_instructions.html": "index.html",
    "t1_cases.html": "t1/index.html",
}
NOINDEX = '<meta name="robots" content="noindex, nofollow">\n'


def main() -> None:
    for src_name, dest_name in PAGES.items():
        html = (SRC / src_name).read_text(encoding="utf-8")
        # the description tag written for the claude.ai copy of the page is not needed here
        html = re.sub(r'<meta name="claude:search"[^>]*>\n', "", html)
        if 'name="robots"' not in html:
            if "<head>\n" not in html:
                sys.exit(f"{src_name}: no <head> line to insert the noindex tag after")
            html = html.replace("<head>\n", "<head>\n" + NOINDEX, 1)
        dest = DEST / dest_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
        print(f"{src_name} -> public/rectification-challenge/{dest_name} ({len(html):,} bytes)")

    if "--deploy" in sys.argv:
        run = lambda *cmd: subprocess.run(cmd, cwd=WEB, check=True)
        run("git", "add", "public/rectification-challenge", "scripts/sync-rectification.py")
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=WEB).returncode == 0:
            print("No changes to deploy.")
            return
        run("git", "commit", "-m", "Update blind rectification challenge page")
        run("git", "push")
        print("Pushed; Vercel will redeploy in a minute or two.")


if __name__ == "__main__":
    main()
