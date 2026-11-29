from pathlib import Path
import re

for p in [Path("index.html"), Path("on-track/index.html"), Path("off-track/index.html")]:
    text = p.read_text(encoding="utf-8", errors="replace")
    print("=" * 60)
    print(p)
    scripts = re.findall(r"<script[^>]*(?:src|type)=[^>]*>", text, re.I)
    for s in scripts:
        if any(k in s.lower() for k in ("lando", "transition", "taxi", "rive", "gold", "schunk", "main")):
            print("SCRIPT:", s[:300])
    for pat in [
        'class="transition-w"',
        "data-rive-primary",
        "transitions-rive-isolate",
        'data-page="',
        "data-taxi",
        "page-transition.riv",
        "lando.gold-v3.js",
    ]:
        print(f"  {pat!r} count={text.count(pat)}")
    idx = text.find('class="transition-w"')
    if idx >= 0:
        print("TRANSITION MARKUP:")
        print(text[idx - 100 : idx + 700])
    else:
        print("NO transition-w markup element")
    # find all CSS rules mentioning transition-w
    for m in re.finditer(r"[^\n]{0,40}\.transition-w[^{]*\{[^}]+\}", text):
        print("CSS:", m.group(0)[:350].replace("\n", " "))
    # custom style blocks that hide things early
    for m in re.finditer(r"\.transition[^{]*\{[^}]{0,400}\}", text):
        css = m.group(0)
        if any(k in css for k in ("display", "visibility", "z-index", "opacity", "pointer")):
            print("TRANS CSS:", css[:400].replace("\n", " "))

# isolate script existence
print("\nFILE CHECK:")
for p in Path("js").glob("*"):
    if "trans" in p.name.lower() or "rive" in p.name.lower() or "gold" in p.name.lower():
        print(" ", p)
