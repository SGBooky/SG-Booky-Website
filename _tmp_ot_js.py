from pathlib import Path

js = Path("js/lando.gold-v3.js").read_text(encoding="utf-8", errors="replace")

# Find key function bodies by searching for signatures and printing a window
needles = {
    "BL def": "async function BL()",
    "H$ def": "function H$()",
    "cL def": "function cL(",
    "init path 3500": "setTimeout(()=>{H$()},3500)",
    "querySelector transition": 'document.querySelector(".transition-w")',
    "page-transition artboard": 'artboard:"page-transition"',
}

for label, needle in needles.items():
    i = js.find(needle)
    print("=" * 60)
    print(label, "at", i)
    if i >= 0:
        start = max(0, i - 200)
        end = min(len(js), i + 900)
        print(js[start:end])

# Find all H$() call sites
print("\n=== H$() call sites ===")
idx = 0
while True:
    i = js.find("H$()", idx)
    if i < 0:
        break
    print(i, ":", js[max(0, i - 80) : i + 40])
    idx = i + 1

print("\n=== cL( call sites ===")
idx = 0
while True:
    i = js.find("cL(", idx)
    if i < 0:
        break
    # skip function definition
    ctx = js[max(0, i - 40) : i + 80]
    print(i, ":", ctx)
    idx = i + 1

print("\n=== BL( call sites ===")
idx = 0
n = 0
while n < 15:
    i = js.find("BL(", idx)
    if i < 0:
        break
    ctx = js[max(0, i - 40) : i + 60]
    if "function" not in ctx[:50]:
        print(i, ":", ctx)
        n += 1
    idx = i + 1
