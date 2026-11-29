from pathlib import Path

js = Path("js/lando.gold-v3.js").read_text(encoding="utf-8", errors="replace")

for needle in [
    "function CD(",
    "function BD(",
    "function KD(",
    "function LL(",
    "function ID(",
    "function ED(",
    "data-start",
    'querySelector(".page-w")',
    "page-w",
    "is-transitioning",
    "visibility",
]:
    print("\n====", needle, "====")
    start = 0
    n = 0
    while n < 5:
        i = js.find(needle, start)
        if i < 0:
            break
        # skip noise for visibility in three.js etc - only near transition vars
        ctx = js[max(0, i - 60) : i + 280]
        if needle in ("visibility", "page-w") and "ZK" not in ctx and "transition" not in ctx.lower() and "page-w" not in ctx and "data-start" not in ctx:
            start = i + 1
            continue
        print(i, ":", ctx.replace("\n", " "))
        start = i + 1
        n += 1

# Check isolate script
iso = Path("js/transitions-rive-isolate.js")
print("\nisolate size", iso.stat().st_size)
data = iso.read_text(encoding="utf-8", errors="replace")
print("isolate head:", data[:500])
print("has page-transition", "page-transition" in data)
print("has transition-w", "transition-w" in data)
