from pathlib import Path
import re

js = Path("js/lando.gold-v3.js").read_text(encoding="utf-8", errors="replace")

# Find H$ definition variants
for pat in [r"function H\$\(", r"async function H\$\(", r"H\$=async", r"H\$=function", r"var H\$=", r"let H\$=", r"const H\$="]:
    for m in re.finditer(pat, js):
        print("DEF", pat, "at", m.start())
        print(js[m.start() : m.start() + 1200])
        print("---")

# Print region around visibility hidden for ZK
for needle in [
    'ZK.style.visibility="hidden"',
    'ZK.style.visibility="visible"',
    "transitionInInput",
    "transitionOutInput",
    "initialInput.value",
    "Z$.style.opacity",
    "Z$.style.display",
    "data-start",
]:
    idx = 0
    print("\n###", needle)
    while True:
        i = js.find(needle, idx)
        if i < 0:
            break
        print(i, ":", js[max(0, i - 150) : i + 200].replace("\n", " "))
        idx = i + 1
        if idx - i > 500000:
            break

# Find await BL
print("\n### BL awaits / calls")
for m in re.finditer(r".{0,60}BL\(.{0,40}", js):
    s = m.group(0)
    if "function BL" in s:
        continue
    print(s)
