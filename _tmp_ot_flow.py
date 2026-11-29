from pathlib import Path

js = Path("js/lando.gold-v3.js").read_text(encoding="utf-8", errors="replace")

# Full initial-load block around dataset.page init
i = js.find('ctor("[data-page]")')
print("INIT BLOCK:\n")
print(js[i : i + 2500])

print("\n\n==== cL full ====\n")
i = js.find("function cL(A){")
print(js[i : i + 1800])

print("\n\n==== lL / transition out ====\n")
i = js.find("function lL(")
print(js[i : i + 900] if i >= 0 else "not found as function lL")
# try other patterns
for needle in ["lL=function", "function lL", "lL(A)", "Transitioning out"]:
    j = js.find(needle)
    print(needle, j)
    if j >= 0:
        print(js[j : j + 700])
        print("---")

print("\n\n==== Taxi transition class ====\n")
i = js.find("onEnter({to:A")
print(js[i - 400 : i + 900])

print("\n\n==== initialLoad ====\n")
i = js.find("initialLoad(){")
print(js[i : i + 600])

# Check if _$ exists and what it does (on-track init)
print("\n\n==== _$ function ====\n")
for needle in ["function _$()", "function _$(", "_$=()=>{"]:
    j = js.find(needle)
    print(needle, j)
    if j >= 0:
        print(js[j : j + 800])
