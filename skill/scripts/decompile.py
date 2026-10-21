#!/usr/bin/env python3
"""Decompile a jar into a folder of .java files you can grep and read normally.

Uses the bundled Vineflower (vineflower-*.jar beside this script). Works on the
game's jars, mod jars and PatchLib's jars. Never use javap, strings or hex
dumps instead: they cost far more context and garble obfuscated names.

  decompile.py <jar> <out-folder> [--only a/b/C ...] [--java <java>] [--force]

      Decompiles <jar> and writes one .java per class under <out-folder>,
      package path preserved (com/fs/starfarer/campaign/CampaignState.java).
      Then use your normal tools: grep, find, your editor's search, or an
      agent's file tools.

      --only takes internal names with '/' (prefix match: a class, its inner
      classes, or a whole package) and may be repeated. Without --only the
      whole jar is decompiled (starfarer_obf.jar takes well under a minute)
      and reused on later runs while the input jar is unchanged; a --only run
      always runs and is never reused as a whole-jar result.

      Windows-unsafe names are handled for you: entries whose names are too
      long, reserved (con, nul, ...), colliding only by case, or over the path
      budget are written as _c<N>.java / _p<N>/ and listed in
      <out-folder>/_renames.csv (original, on_disk, reason). File contents
      keep the real names, so grepping content is unaffected; only a lookup
      by file name needs the csv.

  decompile.py impls <out-folder> <TypeName> [--filter text]

      Lists the classes whose declaration extends or implements TypeName
      (simple or qualified). Needed because the decompiler wraps long
      interface lists across lines, so a grep for "implements .*Name" misses
      some classes (the ship implementation among them). Inner classes
      included. --filter restricts to paths containing text.

Java: --java <path to java executable>, else $JAVA_HOME/bin/java, else "java"
on PATH. The game's bundled Java works (Windows: <install>/jre/bin/java.exe).
"""
import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MARKER = "_decompiled.json"
RENAMES = "_renames.csv"

# Windows-safety budget: NTFS allows 255 per segment, but a deep scratch folder
# plus long obfuscated names blows the 260-char MAX_PATH fast.
MAX_SEGMENT = 60
MAX_REL_PATH = 120
RESERVED = {"con", "prn", "aux", "nul"} | {"com%d" % i for i in range(1, 10)} | {"lpt%d" % i for i in range(1, 10)}


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def find_vineflower():
    jars = sorted(f for f in os.listdir(HERE) if re.match(r"vineflower-.*\.jar$", f))
    if not jars:
        fail("no vineflower-*.jar beside " + __file__)
    return os.path.join(HERE, jars[-1])


def find_java(explicit):
    candidates = []
    if explicit:
        candidates.append(explicit)
    home = os.environ.get("JAVA_HOME")
    if home:
        candidates.append(os.path.join(home, "bin", "java.exe" if os.name == "nt" else "java"))
    candidates.append(shutil.which("java"))
    for c in candidates:
        if c and (os.path.isfile(c) or shutil.which(c)):
            return c
    fail("no java found. Pass --java <path to java executable>; Starsector's bundled Java works "
         "(Windows: <install>/jre/bin/java.exe, Linux: <install>/jre_linux/bin/java).")


def long_path(path):
    """Extended-length prefix so deep output folders don't hit MAX_PATH on Windows."""
    if os.name == "nt":
        path = os.path.abspath(path)
        if not path.startswith("\\\\?\\"):
            path = "\\\\?\\" + path
    return path


# ---------------------------------------------------------------- safe names

def segment_unsafe(seg):
    stem = seg.split(".", 1)[0].lower()
    return len(seg) > MAX_SEGMENT or stem in RESERVED


def plan_names(entries):
    """Returns ({orig: safe}, [(orig, safe, reason)]), renaming as little as possible."""
    mapping, renames = {}, []
    counters = {"p": 0, "c": 0}
    all_dirs = set()
    for rel in entries:
        parts = rel.split("/")
        for i in range(len(parts) - 1):
            all_dirs.add("/".join(parts[:i + 1]))
    resolved_dirs, children_taken = {}, {}
    for d in sorted(all_dirs):
        parts = d.split("/")
        parent = "/".join(parts[:-1])
        safe_parent = resolved_dirs.get(parent, parent) if parent else ""
        seg = parts[-1]
        taken = children_taken.setdefault(safe_parent, set())
        new_seg = seg
        if segment_unsafe(seg) or seg.lower() in taken:
            counters["p"] += 1
            new_seg = "_p%d" % counters["p"]
        taken.add(new_seg.lower())
        resolved_dirs[d] = (safe_parent + "/" + new_seg) if safe_parent else new_seg
    for rel in sorted(entries):
        parts = rel.split("/")
        d = "/".join(parts[:-1])
        safe_d = resolved_dirs.get(d, d)
        fn = parts[-1]
        taken = children_taken.setdefault(safe_d, set())
        reason, new_fn = None, fn
        full = (safe_d + "/" + fn) if safe_d else fn
        if segment_unsafe(fn):
            reason = "long-or-reserved-name"
        elif fn.lower() in taken:
            reason = "case-collision"
        elif len(full) > MAX_REL_PATH:
            reason = "path-too-long"
        if reason:
            counters["c"] += 1
            new_fn = "_c%d.java" % counters["c"]
        taken.add(new_fn.lower())
        safe_rel = (safe_d + "/" + new_fn) if safe_d else new_fn
        mapping[rel] = safe_rel
        if safe_rel != rel:
            renames.append((rel, safe_rel, reason or "parent-dir-renamed"))
    return mapping, renames


# ---------------------------------------------------------------- decompile

def jar_fingerprint(jar):
    st = os.stat(jar)
    return {"jar": os.path.abspath(jar), "size": st.st_size, "mtime": int(st.st_mtime)}


def cmd_decompile(args):
    jar = os.path.abspath(args.jar)
    out = os.path.abspath(args.out)
    if not os.path.isfile(jar):
        fail("input jar not found: " + jar)
    whole = not args.only
    fp = jar_fingerprint(jar)
    marker_path = os.path.join(out, MARKER)
    if whole and not args.force and os.path.isfile(marker_path):
        try:
            old = json.load(io.open(marker_path, encoding="utf-8"))
        except ValueError:
            old = {}
        if old.get("whole") and {k: old.get(k) for k in fp} == fp:
            print("reusing existing decompilation of an unchanged jar: " + out)
            return
    if os.path.isdir(out):
        shutil.rmtree(long_path(out))
    os.makedirs(long_path(out), exist_ok=True)

    # Vineflower must write to a .jar: with a folder target it dies on obfuscated
    # names that are not valid Windows file names. We extract it ourselves.
    tmp_jar = os.path.join(out, "_decompile.partial.jar")
    cmd = [find_java(args.java), "-jar", find_vineflower(), "--silent"]
    for only in args.only or []:
        cmd.append("--only=" + (only if "/" in only else only.replace(".", "/")))
    cmd += [jar, tmp_jar]
    print("running: " + " ".join(cmd))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not os.path.isfile(tmp_jar):
        tail = "\n".join(((proc.stdout or "") + (proc.stderr or "")).splitlines()[-30:])
        fail("Vineflower failed (exit %s). Last output:\n%s" % (proc.returncode, tail))

    with zipfile.ZipFile(tmp_jar) as zf:
        entries = sorted(n for n in zf.namelist() if n.endswith(".java"))
        mapping, renames = plan_names(entries)
        for rel in entries:
            target = os.path.join(out, *mapping[rel].split("/"))
            os.makedirs(long_path(os.path.dirname(target)), exist_ok=True)
            with open(long_path(target), "wb") as f:
                f.write(zf.read(rel))
    os.unlink(tmp_jar)
    with io.open(os.path.join(out, RENAMES), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["original", "on_disk", "reason"])
        w.writerows(renames)
    info = dict(fp, whole=whole, only=list(args.only or []), files=len(entries))
    with io.open(marker_path, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=1)
    print("wrote %d .java files to %s (%d renamed, see %s)" % (len(entries), out, len(renames), RENAMES))
    if not entries:
        print("WARNING: no classes matched. --only takes internal names like com/fs/starfarer/campaign/CampaignState")


# ---------------------------------------------------------------- impls

DECL_RX = re.compile(r"^\s*(?:(?:public|protected|private|abstract|final|static|strictfp)\s+)*(?:class|interface|enum|record)\s+\w")


def declarations(text):
    """Yields (line_no, header) for every type declaration, header joined up to its opening brace."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if DECL_RX.match(lines[i]):
            start = i
            buf = [lines[i].strip()]
            while "{" not in lines[i] and i + 1 < len(lines) and i - start < 40:
                i += 1
                buf.append(lines[i].strip())
            yield start + 1, " ".join(buf)
        i += 1


def cmd_impls(args):
    root = os.path.abspath(args.folder)
    if not os.path.isdir(root):
        fail("not a folder: " + root)
    simple = args.type.rsplit(".", 1)[-1]
    rx = re.compile(r"\b(?:extends|implements)\b(.*?)\{", re.S)
    name_rx = re.compile(r"(?<![\w.])(?:[\w.]+\.)?" + re.escape(simple) + r"(?![\w])")
    hits = 0
    for dirpath, _, files in os.walk(long_path(root)):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, long_path(root)).replace(os.sep, "/")
            if args.filter and args.filter not in rel:
                continue
            with open(path, "rb") as f:
                text = f.read().decode("utf-8", "replace")
            if simple not in text:
                continue
            for line_no, header in declarations(text):
                m = rx.search(header)
                if m and name_rx.search(m.group(1)):
                    print("%s:%d: %s" % (rel, line_no, header[:200]))
                    hits += 1
    print("%d declarations" % hits, file=sys.stderr)


# ---------------------------------------------------------------- main

def main():
    argv = sys.argv[1:]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    if argv and argv[0] == "impls":
        p.add_argument("cmd")
        p.add_argument("folder")
        p.add_argument("type", help="simple or qualified type name, e.g. ShipAPI")
        p.add_argument("--filter", help="only files whose path contains this")
        args = p.parse_args(argv)
        cmd_impls(args)
        return
    p.add_argument("jar")
    p.add_argument("out")
    p.add_argument("--only", action="append", help="internal name prefix, e.g. com/fs/starfarer/campaign/CampaignState")
    p.add_argument("--java", help="java executable")
    p.add_argument("--force", action="store_true", help="redo even if the output is up to date")
    args = p.parse_args(argv)
    cmd_decompile(args)


if __name__ == "__main__":
    main()
