#!/usr/bin/env python3
"""Publish site/ and quiz/ to a GitHub Pages branch (default: gh-pages).

Usage (from repo root):
    python tools/publish_pages.py                 # commit a snapshot of main to gh-pages, local only
    python tools/publish_pages.py --push          # ...and push the branch to origin
    python tools/publish_pages.py --dry-run       # show what would change, write nothing
    python tools/publish_pages.py --ref HEAD      # snapshot the current checkout instead of main

The branch root holds site/ and quiz/ side by side (their relative links depend on
that), a landing page built from tools/pages/index.html, and .nojekyll. The snapshot
is taken from the committed state of --ref (default main), so commit your changes (and rebuild the
site with tools/build_site.py first, if the map changed) before publishing.

It never touches your working tree, index or current branch: it builds the tree
with git plumbing and moves the branch ref. Each publish adds one commit on top of
the existing branch, or does nothing when the content is unchanged.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "tools" / "pages" / "index.html"
PUBLISH = ("site", "quiz")


def git(*args: str, env: dict | None = None, input: bytes | None = None, check: bool = True,
        cwd: Path = ROOT) -> bytes:
    p = subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=cwd, input=input,
                       capture_output=True, env={**os.environ, **(env or {})})
    if check and p.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{p.stderr.decode(errors='replace').strip()}")
    return p.stdout


def text(*args: str, **kw) -> str:
    return git(*args, **kw).decode("utf-8", errors="replace").strip()


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def landing_page(dest: Path) -> None:
    manifest = json.loads((dest / "quiz" / "questions" / "manifest.json").read_text(encoding="utf-8"))
    questions = 0
    for b in manifest["branches"]:
        data = json.loads((dest / "quiz" / "questions" / f"{b['id']}.json").read_text(encoding="utf-8"))
        questions += len(data["questions"])
    html = TEMPLATE.read_text(encoding="utf-8")
    for key, val in (("branches", len(manifest["branches"])), ("nodes", len(manifest["nodes"])), ("questions", questions)):
        html = html.replace("{{" + key + "}}", str(val))
    write(dest / "index.html", html)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default="main", help="git ref to snapshot (default main)")
    ap.add_argument("--branch", default="gh-pages", help="branch to publish to (default gh-pages)")
    ap.add_argument("--push", action="store_true", help="push the branch to origin afterwards")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--dry-run", action="store_true", help="report what would change and write nothing")
    args = ap.parse_args()

    sha = text("rev-parse", "--verify", f"{args.ref}^{{commit}}")
    short = sha[:7]
    target = text("rev-parse", "--verify", "--quiet", f"refs/heads/{args.branch}", check=False)
    if target and sha == target:
        sys.exit(f"--ref {args.ref} is the same commit as {args.branch}; publish from your source branch "
                 f"(default main) instead")

    for d in PUBLISH:
        if git("ls-tree", "-d", sha, d + "/").strip() == b"":
            sys.exit(f"{d}/ does not exist in {args.ref}; nothing to publish")
    dirty = text("status", "--porcelain", "--", *PUBLISH)
    if dirty and sha == text("rev-parse", "HEAD"):
        print("Note: uncommitted changes under site/ or quiz/ are NOT published (only the committed state is):")
        print("\n".join("  " + line for line in dirty.splitlines()[:8]))

    with tempfile.TemporaryDirectory(prefix="publish_pages_") as tmp:
        dest = Path(tmp) / "tree"
        dest.mkdir()
        tar = git("archive", "--format=tar", sha, *PUBLISH)
        with tarfile.open(fileobj=io.BytesIO(tar)) as tf:
            try:
                tf.extractall(dest, filter="data")
            except TypeError:  # Python < 3.12: no extraction filter
                tf.extractall(dest)
        landing_page(dest)
        write(dest / ".nojekyll", "")

        # Build a tree object from that directory without touching the real index.
        env = {"GIT_DIR": str(Path(text("rev-parse", "--absolute-git-dir"))),
               "GIT_WORK_TREE": str(dest), "GIT_INDEX_FILE": str(Path(tmp) / "index")}
        git("add", "-A", "--force", ".", env=env, cwd=dest)
        tree = text("write-tree", env=env, cwd=dest)

    ref = f"refs/heads/{args.branch}"
    parent = text("rev-parse", "--verify", "--quiet", ref, check=False)
    if parent and text("rev-parse", f"{parent}^{{tree}}") == tree:
        print(f"{args.branch} is already up to date with {args.ref} ({short}); nothing to publish.")
        commit = parent
    else:
        files = text("ls-tree", "-r", "--name-only", tree).count("\n") + 1
        if parent:
            changed = text("diff-tree", "-r", "--name-only", parent, tree).splitlines()
            stat = f"{len(changed)} files changed"
        else:
            stat = f"new branch, {files} files"
        print(f"{args.branch}: {stat}")
        if args.dry_run:
            print("Dry run: nothing written.")
            return 0
        msg = f"Publish site and quiz from {short}\n\nSnapshot of site/ and quiz/ at {sha}, plus the landing page and .nojekyll.\n"
        cmd = ["commit-tree", tree, "-m", msg] + (["-p", parent] if parent else [])
        commit = text(*cmd)
        git("update-ref", ref, commit, *([parent] if parent else []))
        print(f"Committed {commit[:7]} to {args.branch}.")

    if args.push:
        if args.dry_run:
            print("Dry run: would push.")
        else:
            out = subprocess.run(["git", "push", args.remote, f"{args.branch}:{args.branch}"], cwd=ROOT)
            if out.returncode != 0:
                sys.exit("push failed; sign in and run: git push " + args.remote + " " + args.branch)
    else:
        print(f"Not pushed. To publish: git push {args.remote} {args.branch}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
