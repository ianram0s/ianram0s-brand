"""Render HTML or SVG with headless Chrome.

  python3 render.py pdf  in.html out.pdf
  python3 render.py png  in.svg|in.html out.png WIDTH HEIGHT [--opaque]

Chrome is taken from $CHROME, then PATH, then the Playwright cache.
"""
import glob, os, pathlib, shutil, subprocess, sys


def chrome():
    found = [os.environ.get("CHROME")]
    found += [shutil.which(n) for n in ("chrome-headless-shell", "google-chrome", "chromium", "chromium-browser")]
    found += sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")), reverse=True)
    for path in found:
        if path and os.path.exists(path):
            return path
    sys.exit("Chrome not found. Install it or set CHROME=/path/to/chrome.")


def run(src, *flags):
    url = pathlib.Path(src).resolve().as_uri()
    base = [chrome(), "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=4000"]
    subprocess.run([*base, *flags, url], check=True, timeout=60, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)


def png(src, out, width, height, opaque=False):
    bg = [] if opaque else ["--default-background-color=00000000"]
    run(src, *bg, f"--window-size={width},{height}", f"--screenshot={out}")


def pdf(src, out):
    run(src, "--no-pdf-header-footer", f"--print-to-pdf={out}")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--opaque"]
    if len(a) == 3 and a[0] == "pdf":
        pdf(a[1], a[2])
    elif len(a) == 5 and a[0] == "png":
        png(a[1], a[2], int(a[3]), int(a[4]), "--opaque" in sys.argv)
    else:
        sys.exit(__doc__)
    print(a[2])
