"""Screenshot every SVG drawing in a Clarity page, in its real place on the page, at phone (375px) and desktop width.
Usage: python3 view.py page.html   (saves one image per 5 drawings: phones on top, desktops below, both left to right)"""
import pathlib, re, shutil, subprocess, sys, tempfile

sys.stdout.reconfigure(encoding="utf-8")
page = pathlib.Path(sys.argv[1]).resolve(strict=True)
names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "microsoft-edge", "msedge")
apps = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")
chrome = next(filter(None, map(shutil.which, names + apps)), None)
if not chrome:
    sys.exit("No Chrome found. Use your own browser tool at 375px and 1280px, or say you didn't view the page.")

# Give each drawing an id, so an iframe can scroll to it with #id (Chrome opens a closed <details> to show it).
ids = []


def tag(m):
    if found := re.search(r'\bid="([^"]+)"', m[0]):
        ids.append(found[1])
        return m[0]
    ids.append(f"clarity-view-{len(ids) + 1}")
    return m[0].replace("<svg", f'<svg id="{ids[-1]}"', 1)


tmp = pathlib.Path(tempfile.mkdtemp(prefix="clarity-view-"))
copy = tmp / "page.html"
copy.write_text(re.sub(r"<svg\b[^>]*\bviewBox[^>]*>", tag, page.read_text(encoding="utf-8")), encoding="utf-8")
if not ids:
    sys.exit("No SVG drawing in the page: nothing to view.")


def tiles(chunk, width, height, zoom=1):
    # Iframes, because headless Chrome won't lay a window out as narrow as 375px.
    return '<div class="row">' + "".join(
        f'<div style="width:{width}px;height:{height}px;zoom:{zoom}">'
        f'<iframe src="{copy.as_uri()}#{i}" style="width:{width}px;height:{height}px"></iframe></div>' for i in chunk) + "</div>"


error = ""
for n in range(0, len(ids), 5):
    chunk = ids[n:n + 5]
    sheet = ("<!DOCTYPE html><style>body{margin:0;background:#888}.row{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:10px}"
             ".row>div{overflow:hidden;flex:none}iframe{border:0;display:block}</style>"
             + tiles(chunk, 375, 560) + tiles(chunk, 1280, 1200, 0.5))
    (tmp / "sheet.html").write_text(sheet, encoding="utf-8")
    shot = tmp / f"view-{n // 5 + 1}.png"
    try:
        run = subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp / 'profile'}",
                              f"--window-size=1940,{570 + -(-len(chunk) // 3) * 610}", f"--screenshot={shot}", (tmp / "sheet.html").as_uri()],
                             capture_output=True, text=True, timeout=60)
        error = run.stderr[-500:]
    except subprocess.TimeoutExpired:
        error = "Chrome timed out."
    if not shot.exists():
        sys.exit(f"Screenshot failed: {error}")
    print(f"Saved {shot} (drawings {n + 1}–{n + len(chunk)} of {len(ids)})")
shutil.rmtree(tmp / "profile", ignore_errors=True)
