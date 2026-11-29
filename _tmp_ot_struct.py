from pathlib import Path
import re

for p in [Path("index.html"), Path("on-track/index.html")]:
    t = p.read_text(encoding="utf-8")
    print("=" * 60, p)
    print("lines", t.count("\n") + 1, "chars", len(t))
    print("DOCTYPE count", t.lower().count("<!doctype"))
    print("html tags", len(re.findall(r"<html\b", t, re.I)), "/", len(re.findall(r"</html>", t, re.I)))
    print("head tags", len(re.findall(r"<head\b", t, re.I)), "/", len(re.findall(r"</head>", t, re.I)))
    print("body tags", len(re.findall(r"<body\b", t, re.I)), "/", len(re.findall(r"</body>", t, re.I)))
    # where does </head> and <body appear
    for tag in ["</head>", "<body", "transition-w", "lando.gold-v3"]:
        print(f"  first {tag!r} at", t.find(tag if tag != "lando.gold-v3" else "lando.gold-v3.js"))
    # Is gold script before or after </head>?
    head_end = t.find("</head>")
    gold_positions = [m.start() for m in re.finditer(r"lando\.gold-v3\.js", t)]
    print("  gold positions", gold_positions, "head_end", head_end)
    for gp in gold_positions:
        # are we inside a comment?
        before = t[max(0, gp - 80) : gp]
        in_comment = "<!--" in before and "-->" not in before[before.rfind("<!--") :]
        print(f"   gold@{gp} in_comment={in_comment} before_head_end={gp < head_end}")
        print("   context:", t[gp - 60 : gp + 40].replace("\n", "\\n"))

    # first 500 chars after doctype structure markers
    m = re.search(r"</head>\s*<body[^>]*>", t, re.I)
    if m:
        print(" head/body junction:", m.group(0)[:120])
        print(" junction at", m.start())
    else:
        print(" NO clean </head><body> junction!")
        # show near first body
        bi = t.lower().find("<body")
        print(" near body:", t[bi - 200 : bi + 100].replace("\n", "\\n") if bi >= 0 else "none")
