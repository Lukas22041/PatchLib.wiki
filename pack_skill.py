#!/usr/bin/env python3
"""Pack the PatchLib agent skill: skill/  ->  patchlib.skill (this folder).

Run this after ANY change under skill/, so the download link to patchlib.skill
always serves the current skill:

    python pack_skill.py

What it does
- Copies everything under skill/ into a zip named patchlib.skill, files at the
  zip root (SKILL.md at the top level, like a normal skill folder).
- Renames *.txt to *.md on the way in. Reason: this repository is a GitHub
  wiki, and GitHub renders every .md file anywhere in a wiki repo as a wiki
  page. Keeping the skill's markdown as .txt in the repo keeps it out of the
  wiki's page list; agents still get .md inside the packed skill. (The skill
  sources may also be kept as .md while being worked on; the packer accepts
  both, but a .txt and a .md of the same name is an error.)
- Validates the frontmatter of SKILL.md (name "patchlib", description present
  and at most 1024 characters) and that the API sources and Vineflower are in.
- Writes the zip deterministically (sorted entries, fixed timestamps), so a
  repack without content changes produces a byte-identical file and git sees
  no diff.

Conventions for editing the skill
- The skill's version label is the PatchLib version it was built from; bump
  it in SKILL.md (title, frontmatter, section 2) and in library-notes when
  PatchLib's API sources are refreshed from PatchLib/api/src/main/java/patchlib.
- Do not add game files to the skill; it points agents at the user's install.
- Nothing in this repository outside skill/, pack_skill.py and patchlib.skill
  belongs to the skill; the rest is the wiki.
"""
import io
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "skill")
OUT = os.path.join(ROOT, "patchlib.skill")
SKILL_NAME = "patchlib"
MAX_DESCRIPTION = 1024

EXCLUDE_DIRS = {"__pycache__", ".git", ".idea"}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db"}
EXCLUDE_SUFFIXES = (".pyc",)
STORED_SUFFIXES = (".jar", ".zip", ".png", ".gif")  # already compressed
FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def collect():
    """Returns [(arcname, abspath)] sorted by arcname, with .txt -> .md applied."""
    if not os.path.isdir(SRC):
        fail("missing skill folder: " + SRC)
    out = {}
    for dirpath, dirnames, filenames in os.walk(SRC):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for fn in sorted(filenames):
            if fn in EXCLUDE_FILES or fn.endswith(EXCLUDE_SUFFIXES):
                continue
            abspath = os.path.join(dirpath, fn)
            rel = os.path.relpath(abspath, SRC).replace(os.sep, "/")
            arc = rel[:-4] + ".md" if rel.lower().endswith(".txt") else rel
            if arc in out:
                fail("both a .txt and a .md exist for %s (%s and %s)" % (arc, out[arc], abspath))
            out[arc] = abspath
    return sorted(out.items())


def validate(entries):
    names = [a for a, _ in entries]
    if "SKILL.md" not in names:
        fail("skill/ has no SKILL.md or SKILL.txt")
    skill_md = dict(entries)["SKILL.md"]
    text = io.open(skill_md, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail("SKILL.md has no YAML frontmatter block")
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
    if not name or name.group(1) != SKILL_NAME:
        fail("frontmatter name must be '%s'" % SKILL_NAME)
    desc = re.search(r"^description:\s*(?:>-?|\|)?\s*\n((?:[ \t]+.*\n?)+)|^description:\s*(.+)$", fm, re.M)
    if not desc:
        fail("frontmatter has no description")
    body = desc.group(1) or desc.group(2)
    folded = " ".join(l.strip() for l in body.splitlines() if l.strip())
    if len(folded) > MAX_DESCRIPTION:
        fail("description is %d characters; the limit is %d" % (len(folded), MAX_DESCRIPTION))
    if "<" in folded or ">" in folded:
        fail("description must not contain angle brackets")
    if not any(n.startswith("api/patchlib/api/") and n.endswith(".java") for n in names):
        fail("no PatchLib API sources under skill/api/patchlib/api/")
    if not any(re.match(r"scripts/vineflower-.*\.jar$", n) for n in names):
        fail("no scripts/vineflower-*.jar in the skill")
    stray = [n for n in names if n.lower().endswith(".txt")]
    if stray:
        fail("unexpected .txt entries survived renaming: " + ", ".join(stray))
    return folded


def build(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for arc, path in entries:
            info = zipfile.ZipInfo(arc, date_time=FIXED_TIME)
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_STORED if arc.lower().endswith(STORED_SUFFIXES) else zipfile.ZIP_DEFLATED
            with open(path, "rb") as f:
                zf.writestr(info, f.read())
    return buf.getvalue()


def main():
    entries = collect()
    desc = validate(entries)
    data = build(entries)
    old = None
    if os.path.isfile(OUT):
        with open(OUT, "rb") as f:
            old = f.read()
    if old == data:
        print("patchlib.skill unchanged (%d entries, %.2f MB)" % (len(entries), len(data) / 1e6))
        return
    with open(OUT, "wb") as f:
        f.write(data)
    print("wrote %s: %d entries, %.2f MB (description %d chars)" % (OUT, len(entries), len(data) / 1e6, len(desc)))
    for arc, _ in entries:
        if not arc.startswith("api/"):
            print("  " + arc)
    print("  api/patchlib/api/... (%d files)" % sum(1 for a, _ in entries if a.startswith("api/")))


if __name__ == "__main__":
    main()
