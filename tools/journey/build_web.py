"""Builds the browser version of the journey into a folder: index.html,
journey.js, and the zones, atlas and scenery beside it. With --single
everything goes into one HTML file that can be opened or sent as it is.

    python3 tools/journey/build_web.py OUT_DIR [--single FILE.html]
    python3 tools/journey/build_web.py --pages

--pages builds it into docs/play, from where GitHub Pages serves it once that
is committed and pushed.

Needs the Kotlin 1.9 compiler: kotlinc-js on the PATH, or KOTLIN_HOME."""
import argparse
import base64
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GAME = os.path.join(ROOT, "app", "src", "main", "java", "com", "davidsnake", "game")
ASSETS = os.path.join(ROOT, "app", "src", "main", "assets", "journey")
WEB = os.path.join(ROOT, "web")
ICON = os.path.join(ROOT, "app", "src", "main", "res", "mipmap-xxxhdpi", "ic_launcher.png")
PAGES = os.path.join(ROOT, "docs", "play")


def version(built):
    """The app's version and a mark of this very build (its files' bytes): a
    log can only be played again by the game it was played on, and a
    browser's cache must not mix two of them."""
    mark = hashlib.sha256(b"".join(built)).hexdigest()[:6]
    for line in open(os.path.join(ROOT, "app", "build.gradle.kts")):
        if "versionName" in line and '"' in line:
            return line.split('"')[1].rstrip(".") + ".web." + mark
    return "web." + mark


def compile_js(work):
    home = os.environ.get("KOTLIN_HOME")
    tool = os.environ.get("KTC")             # a warm compiler, see its "js" job
    cmd = tool.split() + ["js"] if tool else [os.path.join(home, "bin", "kotlinc-js") if home else "kotlinc-js"]
    home = home or os.path.dirname(os.path.dirname(os.path.realpath(shutil.which("kotlinc-js") or ".")))
    std = os.path.join(home, "lib", "kotlin-stdlib-js.klib")
    src = sorted(glob.glob(os.path.join(GAME, "journey", "*.kt"))) + [
        os.path.join(GAME, f + ".kt") for f in ("Recognizers", "MlModel", "GameEngine", "LabLog", "InputSession", "Fingers")
    ] + sorted(glob.glob(os.path.join(WEB, "*.kt")))
    klib, out = os.path.join(work, "klib"), os.path.join(work, "js")
    common = ["-Xir-only", "-libraries", std, "-ir-output-name", "journey"]
    subprocess.run(cmd + common + ["-ir-output-dir", klib, "-Xir-produce-klib-dir"] + src, check=True)
    subprocess.run(cmd + common + ["-ir-output-dir", out, "-Xir-produce-js", "-Xir-dce", "-Xinclude=" + klib,
                                   "-module-kind", "umd"], check=True)
    return os.path.join(out, "journey.js")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", nargs="?")
    ap.add_argument("--pages", action="store_true", help="into docs/play, for GitHub Pages")
    ap.add_argument("--single")
    ap.add_argument("--no-compile", action="store_true", help="only copy page and assets again")
    a = ap.parse_args()
    if a.pages == bool(a.out):
        ap.error("either OUT_DIR or --pages")
    if a.pages:
        a.out, work = PAGES, tempfile.mkdtemp(prefix="journey-web-")
    else:
        work = os.path.join(a.out, ".work")
    os.makedirs(a.out, exist_ok=True)
    if not a.pages and os.listdir(a.out) and not os.path.isdir(work):
        sys.exit(f"{a.out} holds other files (they would be deleted): choose an empty folder")
    os.makedirs(work, exist_ok=True)
    js = os.path.join(work, "js", "journey.js") if a.no_compile else compile_js(work)
    # the compiler lists interfaces in an order of its own each time: the same source shall make the same page
    code = re.sub(r"(setMetadataFor\([^\[\n]*\[)([^\]\n]*)", lambda m: m[1] + ", ".join(sorted(m[2].split(", "))),
                  open(js, encoding="utf-8").read())
    page = open(os.path.join(WEB, "index.html"), encoding="utf-8").read()
    zones = open(os.path.join(ASSETS, "zones.txt")).read().split()
    names = ["zones.txt", "atlas.txt", "atlas.png"] + [z + ".txt" for z in zones]
    names += sorted(os.path.basename(f) for z in zones for f in glob.glob(os.path.join(ASSETS, z + "_*.png")))
    mine = version([code.encode(), page.encode()] + [open(os.path.join(ASSETS, n), "rb").read() for n in names])
    page = page.replace("<script>\n{", f'<script>const VERSION = "{mine}";</script>\n<script>\n{{', 1)
    for f in glob.glob(os.path.join(a.out, "*.*")):
        os.remove(f)
    for n in names:
        shutil.copyfile(os.path.join(ASSETS, n), os.path.join(a.out, n))
    shutil.copyfile(ICON, os.path.join(a.out, "icon.png"))
    open(os.path.join(a.out, "journey.js"), "w", encoding="utf-8").write(code)
    open(os.path.join(a.out, "index.html"), "w", encoding="utf-8").write(
        page.replace('src="journey.js"', f'src="journey.js?v={mine.split(".")[-1]}"'))
    if a.single:
        files = {}
        for n in names:
            b = open(os.path.join(ASSETS, n), "rb").read()
            files[n] = "data:image/png;base64," + base64.b64encode(b).decode() if n.endswith(".png") else b.decode("utf-8")
        inline = "<script>window.FILES = " + json.dumps(files, ensure_ascii=False).replace("</", "<\\/") + ";</script>\n"
        one = page.replace('<script src="journey.js"></script>', inline + "<script>" + code.replace("</script", "<\\/script") + "</script>")
        open(a.single, "w", encoding="utf-8").write(one)
    size = sum(os.path.getsize(f) for f in glob.glob(os.path.join(a.out, "*.*")))
    print(f"{len(names) + 3} files, {size / 1e6:.2f} MB in {a.out}: {mine}")
    if a.pages:
        shutil.rmtree(work)


if __name__ == "__main__":
    sys.exit(main())
