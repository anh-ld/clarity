"""Screenshot a Clarity page at phone (375px) and desktop width, sliced into one readable image.
Usage: python3 view.py page.html [part]   (part 2, 3, ... shows the next 8000px on phone, 6000px on desktop)"""
import pathlib, shutil, subprocess, sys, tempfile

page = pathlib.Path(sys.argv[1]).resolve(strict=True)
part = int(sys.argv[2]) - 1 if len(sys.argv) > 2 else 0
names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge")
apps = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe")
chrome = next(filter(None, map(shutil.which, names + apps)), None)
if not chrome:
    sys.exit("No Chrome found. Use your own browser tool at 375px and 1280px, or say you didn't view the page.")


def row(width, height, slices, zoom=1):
    # Iframes, because headless Chrome won't lay a window out as narrow as 375px.
    return '<div class="row">' + "".join(
        f'<div style="width:{width}px;height:{height}px;zoom:{zoom}"><iframe src="{page.as_uri()}" '
        f'style="width:{width}px;height:{height * slices * (part + 1)}px;margin-top:-{height * (i + part * slices)}px"></iframe></div>'
        for i in range(slices)) + "</div>"


sheet = ("<!DOCTYPE html><style>body{margin:0;background:#888}.row{display:flex;gap:10px;margin-bottom:10px}"
         ".row>div{overflow:hidden;flex:none}iframe{border:0;display:block}</style>"
         + row(375, 1600, 5) + row(1280, 2000, 3, 0.5))
tmp = pathlib.Path(tempfile.mkdtemp(prefix="clarity-view-"))
(tmp / "sheet.html").write_text(sheet, encoding="utf-8")
shot = tmp / "view.png"
try:
    run = subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp / 'profile'}",
                          "--window-size=1940,2620", f"--screenshot={shot}", (tmp / "sheet.html").as_uri()],
                         capture_output=True, text=True, timeout=60)
    error = run.stderr[-500:]
except subprocess.TimeoutExpired:
    error = "Chrome timed out."
shutil.rmtree(tmp / "profile", ignore_errors=True)
if not shot.exists():
    sys.exit(f"Screenshot failed: {error}")
print(f"Saved {shot} (part {part + 1}; if the page continues past it, run again with part {part + 2})")
