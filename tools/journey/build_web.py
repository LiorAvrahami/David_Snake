"""Builds the browser version of the journey into a folder: index.html,
journey.js, and the zones, atlas and scenery beside it. With --single
everything goes into one HTML file that can be opened or sent as it is.

    python3 tools/journey/build_web.py OUT_DIR [--single FILE.html]
    python3 tools/journey/build_web.py --pages

--pages builds it into docs/play, from where GitHub Pages serves it once that
is committed and pushed. There, all files of a build but its page lie in a
folder of their own, and the build that was committed last stays: browsers
keep a page for ten minutes and more, and an old one must find its own files,
never newer ones.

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
ASSETS = os.environ.get("JOURNEY_ASSETS") or os.path.join(ROOT, "app", "src", "main", "assets", "journey")      # (others: to try them)
WEB = os.path.join(ROOT, "web")
ICON = os.path.join(ROOT, "app", "src", "main", "res", "mipmap-xxxhdpi", "ic_launcher.png")
PAGES = os.path.join(ROOT, "docs", "play")


def sources():
    return sorted(glob.glob(os.path.join(GAME, "journey", "*.kt"))) + [
        os.path.join(GAME, f + ".kt") for f in ("Recognizers", "MlModel", "GameEngine", "LabLog", "InputSession", "Fingers")
    ] + sorted(glob.glob(os.path.join(WEB, "*.*")))


def version(names):
    """The app's version and a mark of all that this build is made from: a
    log can only be played again by the game it was played on."""
    mark = hashlib.sha256()
    for f in sources() + [os.path.join(ASSETS, n) for n in names]:
        mark.update(open(f, "rb").read())
    for line in open(os.path.join(ROOT, "app", "build.gradle.kts")):
        if "versionName" in line and '"' in line:
            return line.split('"')[1].rstrip(".") + ".web." + mark.hexdigest()[:6]
    return "web." + mark.hexdigest()[:6]


def published():
    """The folder of the build that was committed last: browsers may still have its page."""
    r = subprocess.run(["git", "-C", ROOT, "show", "HEAD:docs/play/index.html"], capture_output=True, text=True)
    m = re.search(r'AT = "(\w+)/"', r.stdout)
    return m[1] if m else None


def compile_js(work):
    home = os.environ.get("KOTLIN_HOME")
    tool = os.environ.get("KTC")             # a warm compiler, see its "js" job
    cmd = tool.split() + ["js"] if tool else [os.path.join(home, "bin", "kotlinc-js") if home else "kotlinc-js"]
    home = home or os.path.dirname(os.path.dirname(os.path.realpath(shutil.which("kotlinc-js") or ".")))
    std = os.path.join(home, "lib", "kotlin-stdlib-js.klib")
    src = [f for f in sources() if f.endswith(".kt")]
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
    if a.pages and a.no_compile:
        ap.error("--no-compile needs what an earlier build has left in OUT_DIR")
    page = open(os.path.join(WEB, "index.html"), encoding="utf-8").read()
    zones = open(os.path.join(ASSETS, "zones.txt")).read().split()
    names = ["zones.txt", "atlas.txt", "atlas.png"] + [z + ".txt" for z in zones]
    names += [f"atlas_{z}.png" for z in zones if os.path.exists(os.path.join(ASSETS, f"atlas_{z}.png"))]
    names += sorted(os.path.basename(f) for z in zones for f in glob.glob(os.path.join(ASSETS, z + "_*.png")))
    mine = version(names)
    if a.pages:
        a.out, folder, work = PAGES, mine.split(".")[-1] + "/", tempfile.mkdtemp(prefix="journey-web-")
    else:
        folder, work = "", os.path.join(a.out, ".work")
    os.makedirs(a.out, exist_ok=True)
    if not a.pages and os.listdir(a.out) and not os.path.isdir(work):
        sys.exit(f"{a.out} holds other files (they would be deleted): choose an empty folder")
    os.makedirs(work, exist_ok=True)
    line = '<script>const VERSION = "web", AT = "";</script>'
    assert page.count(line) == 1
    page = page.replace(line, f'<script>const VERSION = "{mine}", AT = "{folder}";</script>')
    inside, index = os.path.join(a.out, folder), os.path.join(a.out, "index.html")
    if a.pages:
        before = published()
        for d in os.listdir(a.out):
            if re.fullmatch(r"[0-9a-f]{6}", d) and d not in (folder[:-1], before) and before != folder[:-1]:
                shutil.rmtree(os.path.join(a.out, d))
    there = os.path.join(inside, "journey.js")
    known = bool(folder) and os.path.exists(there)       # the same source again
    code = open(there if known else os.path.join(work, "js", "journey.js") if a.no_compile else compile_js(work), encoding="utf-8").read()
    for f in glob.glob(os.path.join(a.out, "*.*")):
        os.remove(f)
    if not known:
        os.makedirs(inside, exist_ok=True)
        for n in names:
            shutil.copyfile(os.path.join(ASSETS, n), os.path.join(inside, n))
        open(there, "w", encoding="utf-8").write(code)
    shutil.copyfile(ICON, os.path.join(a.out, "icon.png"))
    open(index, "w", encoding="utf-8").write(page.replace('src="journey.js"', f'src="{folder}journey.js"'))
    if a.single:
        files = {}
        for n in names:
            b = open(os.path.join(ASSETS, n), "rb").read()
            files[n] = "data:image/png;base64," + base64.b64encode(b).decode() if n.endswith(".png") else b.decode("utf-8")
        inline = "<script>window.FILES = " + json.dumps(files, ensure_ascii=False).replace("</", "<\\/") + ";</script>\n"
        one = page.replace('<script src="journey.js"></script>', inline + "<script>" + code.replace("</script", "<\\/script") + "</script>")
        open(a.single, "w", encoding="utf-8").write(one)
    if a.pages:
        shutil.rmtree(work)
    print(f"{mine} in {a.out}")


if __name__ == "__main__":
    sys.exit(main())
