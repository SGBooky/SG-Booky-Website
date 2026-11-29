from pathlib import Path

js = Path("js/lando.gold-v3.js").read_text(encoding="utf-8", errors="replace")

i = js.find("Starting initial load...")
print("around initialLoad:\n", js[i - 100 : i + 1200])

for needle in ["function mL(", "mL=function", "function mL", "mL()"]:
    j = js.find(needle)
    print("\n", needle, j)
    if j >= 0 and needle != "mL()":
        print(js[j : j + 1500])

# Find all mL( calls near taxi
idx = 0
print("\nmL call sites:")
n = 0
while n < 20:
    j = js.find("mL(", idx)
    if j < 0:
        break
    print(j, js[max(0, j - 50) : j + 80].replace("\n", " "))
    idx = j + 1
    n += 1

# Compare head scripts home vs on-track carefully
for p in ["index.html", "on-track/index.html"]:
    t = Path(p).read_text(encoding="utf-8")
    print("\n", p, "has zayo-logo", "zayo-logo-3d" in t)
    print(" has chattie", "chattie" in t.lower() and "type=\"module\"" in t)
    # extract module scripts
    import re
    noc = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    for s in re.findall(r"<script[^>]+src=[^>]+>", noc):
        if any(x in s for x in ("lando", "zayo", "chattie", "three", "module")):
            print(" ", s[:180])
