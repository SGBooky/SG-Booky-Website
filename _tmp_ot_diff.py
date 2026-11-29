from pathlib import Path
import re

def extract_transition_block(text):
    i = text.find('<div class="transition-w">')
    if i < 0:
        return None
    # find matching close roughly
    return text[i : i + 900]

def head_transition_css(text):
    # first style block with transition-w
    m = re.search(r"<style[^>]*>.*?\.transition-w\s*\{[^}]+\}.*?</style>", text, re.S)
    return m.group(0)[:400] if m else None

home = Path("index.html").read_text(encoding="utf-8")
ot = Path("on-track/index.html").read_text(encoding="utf-8")

print("HOME CSS:\n", head_transition_css(home))
print("\nOT CSS:\n", head_transition_css(ot))
print("\nHOME MARKUP:\n", extract_transition_block(home))
print("\nOT MARKUP:\n", extract_transition_block(ot))

# Diff pointer-events
print("\nHome has pointer-events none on transition override:", "pointer-events: none" in (head_transition_css(home) or ""))
print("OT has pointer-events none on transition override:", "pointer-events: none" in (head_transition_css(ot) or ""))

# Check if q$ throws: Z$ without optional chaining
js = Path("js/lando.gold-v3.js").read_text(encoding="utf-8")
i = js.find('Z$=ZK?.querySelector(".transition-btn")')
print("\nq$ init:", js[i : i + 80])

# After H$ hides overlay, is display restored on next EL?
print("\nEL does not reset display/opacity of btn - only visibility of ZK")
print(js[js.find("function EL(") : js.find("function EL(") + 200])

# Recommend: for SPA re-enter after H$ set display:none on btn and maybe need reset
# When does display get reset to show btn again?
for needle in ['Z$.style.display', "transition-btn", 'Z$.style.opacity']:
    idx = 0
    print("\n###", needle)
    while True:
        j = js.find(needle, idx)
        if j < 0:
            break
        print(js[max(0, j - 40) : j + 60].replace("\n", " "))
        idx = j + 1
