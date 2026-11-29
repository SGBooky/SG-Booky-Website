from pathlib import Path
import re

js = Path("js/lando.gold-v3.js").read_text(encoding="utf-8", errors="replace")

# Extract c_ and surrounding init / taxi hooks
for needle in [
    "async function c_()",
    "function O$()",
    "function EL(",
    "Taxi",
    "onEnter",
    "onLeave",
    "transitionOut",
    "EL(",
    "data-start",
    'dataset.page',
    "oB.ON_TRACK",
    "ON_TRACK:",
]:
    print("\n====", needle, "====")
    idx = 0
    n = 0
    while n < 8:
        i = js.find(needle, idx)
        if i < 0:
            break
        print(i, ":", js[max(0, i - 80) : i + 350].replace("\n", " "))
        idx = i + len(needle)
        n += 1

# Shared CSS for transition-w
css = Path("css/lando-offbrand.shared.b89f36bcb.css").read_text(encoding="utf-8", errors="replace")
for m in re.finditer(r"\.transition-w\s*\{[^}]+\}", css):
    print("\nCSS transition-w:", m.group(0))
for m in re.finditer(r"\.transition-rive\s*\{[^}]+\}", css):
    print("\nCSS transition-rive:", m.group(0))
for m in re.finditer(r"\.transition-btn\s*\{[^}]+\}", css):
    print("\nCSS transition-btn:", m.group(0))
# media query variant
i = css.find(".transition-w {", 9600)
print("\n near 9706:", css[i : i + 200] if i > 0 else "n/a")

# Compare active (non-commented) gold script loads
for p in [Path("index.html"), Path("on-track/index.html")]:
    text = p.read_text(encoding="utf-8", errors="replace")
    # crude: remove HTML comments then count
    noc = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    print(p, "active gold count", noc.count("lando.gold-v3.js"))
    print(p, "active isolate count", noc.count("transitions-rive-isolate.js"))
    # page-w data-start
    m = re.search(r'data-start="[^"]*"[^>]*class="page-w"|class="page-w"[^>]*data-start="[^"]*"', noc)
    print(" page-w:", m.group(0) if m else "not found")
    # any early hide of transition in custom styles (outside comments)
    for m in re.finditer(r"[^{}]{0,30}transition[^{]{0,40}\{[^}]{0,200}\}", noc, re.I):
        s = m.group(0)
        if "transition-w" in s or "transition-rive" in s or "transition-btn" in s:
            print(" custom:", s[:250].replace("\n", " "))
