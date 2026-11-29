const fs = require("fs");

const map = {
  "01-summit.jpg": ["Steamboat", "2026"],
  "02-overlook.jpg": ["Horsetooth", "2026"],
  "03-trophy.jpg": ["Chess", "2015"],
  "04-rage-tee.jpg": ["Vegas", "2026"],
  "05-court-black.jpg": ["Vegas", "2026"],
  "06-court-orange.jpg": ["Colorado Springs", "2026"],
  "07-deca.jpg": ["Champion", "2023"],
  "08-wig-cap.jpg": ["Pitbull", "2026"],
  "09-city-night.jpg": ["New York", "2026"],
  "10-us-open-roof.jpg": ["Arthur Ashe", "2026"],
  "11-boat-house.jpg": ["Boat House", "2026"],
  "12-lake-view.jpg": ["Boise", "2026"],
  "13-costume.jpg": ["Pitbull", "2026"],
  "14-armstrong.jpg": ["US Open", "2026"],
  "15-drone-show.jpg": ["MA 250", "2026"],
  "16-deck-laptop.jpg": ["Outer Banks", "2024"],
};

function patchFile(path) {
  let html = fs.readFileSync(path, "utf8");
  let misses = 0;

  for (const [file, [name, year]] of Object.entries(map)) {
    const re = new RegExp(
      `(src="(?:images/moments/|demo-photos/)${file.replace(".", "\\.")}"[\\s\\S]*?alt=")[^"]+("[\\s\\S]*?class="text-title-small-label text">)[^<]+(</h3>[\\s\\S]*?class="text-title-small-label date">)[^<]+`
    );
    const next = html.replace(re, `$1${name}$2${name}$3${year}`);
    if (next === html) {
      // demo html uses label without h3 structure
      const re2 = new RegExp(
        `(src: "demo-photos/${file.replace(".", "\\.")}", name: ")[^"]+(", year: ")[^"]+("`
      );
      const next2 = html.replace(re2, `$1${name}$2${year}$3`);
      if (next2 === html) {
        console.log("MISS", path, file);
        misses += 1;
      } else {
        html = next2;
        console.log("OK", path, file, "->", name, year);
      }
    } else {
      html = next;
      console.log("OK", path, file, "->", name, year);
    }
  }

  fs.writeFileSync(path, html);
  return misses;
}

const files = [
  "C:/Users/bbsch/Desktop/lando-noris/index.html",
  "C:/Users/bbsch/Desktop/lando-noris/preview/gallery-hover-demos.html",
];

let totalMiss = 0;
for (const f of files) {
  if (fs.existsSync(f)) totalMiss += patchFile(f);
}

// Keep patch script in sync
const patchPath = "C:/Users/bbsch/Desktop/lando-noris/preview/patch-helmet-grid.js";
if (fs.existsSync(patchPath)) {
  let patch = fs.readFileSync(patchPath, "utf8");
  for (const [file, [name, year]] of Object.entries(map)) {
    const re = new RegExp(
      `(\\{ src: "images/moments/${file.replace(".", "\\.")}", name: ")[^"]+(", year: ")[^"]+(" \\})`
    );
    patch = patch.replace(re, `$1${name}$2${year}$3`);
  }
  fs.writeFileSync(patchPath, patch);
  console.log("updated patch-helmet-grid.js");
}

process.exit(totalMiss ? 1 : 0);
