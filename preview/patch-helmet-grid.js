const fs = require("fs");
const path = "C:/Users/bbsch/Desktop/lando-noris/index.html";
let html = fs.readFileSync(path, "utf8");

const items = [
  { src: "images/moments/01-summit.jpg", name: "Summit", year: "2025" },
  { src: "images/moments/02-overlook.jpg", name: "Overlook", year: "2025" },
  { src: "images/moments/03-trophy.jpg", name: "Trophy", year: "2018" },
  { src: "images/moments/04-rage-tee.jpg", name: "Rage Tee", year: "2025" },
  { src: "images/moments/05-court-black.jpg", name: "Court", year: "2025" },
  { src: "images/moments/06-court-orange.jpg", name: "Match", year: "2025" },
  { src: "images/moments/07-deca.jpg", name: "DECA Gold", year: "2025" },
  { src: "images/moments/08-wig-cap.jpg", name: "Transit", year: "2025" },
  { src: "images/moments/09-city-night.jpg", name: "City Night", year: "2026" },
  { src: "images/moments/10-us-open-roof.jpg", name: "Arthur Ashe", year: "2025" },
  { src: "images/moments/11-boat-house.jpg", name: "Boat House", year: "2025" },
  { src: "images/moments/12-lake-view.jpg", name: "Lake View", year: "2025" },
  { src: "images/moments/13-costume.jpg", name: "Costume", year: "2025" },
  { src: "images/moments/14-armstrong.jpg", name: "Armstrong", year: "2025" },
  { src: "images/moments/15-drone-show.jpg", name: "MA 250", year: "2025" },
  { src: "images/moments/16-deck-laptop.jpg", name: "Deck Work", year: "2025" },
];

function card(item) {
  return `                  <div role="listitem" class="helmet-grid-item-w w-dyn-item">
                    <div class="helmet-grid-item-w">
                      <div data-helmet-item="" class="helmet-grid-item">
                        <div class="helmet-grid-frame-w destop">
                          <div class="helmet-grid-frame is-overlay w-embed"><svg width="100%" height="100%"
                              viewBox="0 0 407 411" fill="none" xmlns="http://www.w3.org/2000/svg">
                              <path
                                d="M8 1h390.89a7 7 0 0 1 7 7v356.983a7 7 0 0 1-7 7H263.329a23.999 23.999 0 0 0-18.766 9.038l-16.499 20.694A21.999 21.999 0 0 1 210.862 410H8a7 7 0 0 1-7-7V8a7 7 0 0 1 7-7Z"
                                stroke="var(--color--lime)" stroke-width="2" />
                            </svg></div>
                          <div class="helmet-grid-frame is-base w-embed"><svg width="100%" height="100%"
                              viewBox="0 0 407 411" fill="none" xmlns="http://www.w3.org/2000/svg">
                              <path
                                d="M8 .5h390.89a7.5 7.5 0 0 1 7.5 7.5v356.983a7.5 7.5 0 0 1-7.5 7.5H263.329a23.502 23.502 0 0 0-18.375 8.849l-16.499 20.695a22.502 22.502 0 0 1-17.593 8.473H8A7.5 7.5 0 0 1 .5 403V8A7.5 7.5 0 0 1 8 .5Z"
                                stroke="currentColor" stroke-width="2" vector-effect="non-scaling-stroke" />
                            </svg></div>
                        </div>
                        <div class="helmet-grid-frame-w mobile">
                          <div class="helmet-grid-frame is-overlay w-embed"><svg width="100%" height="100%"
                              viewBox="0 0 187 188" fill="none" xmlns="http://www.w3.org/2000/svg">
                              <path
                                d="M8 .5h170.12a7.5 7.5 0 0 1 7.5 7.5v154.61a7.5 7.5 0 0 1-7.5 7.5H60.681a10.5 10.5 0 0 0-8.21 3.954l-7.86 9.858a9.5 9.5 0 0 1-7.427 3.578H8A7.5 7.5 0 0 1 .5 180V8A7.5 7.5 0 0 1 8 .5Z"
                                stroke="var(--color--lime)" stroke-width="2" />
                            </svg></div>
                          <div class="helmet-grid-frame is-base w-embed"><svg width="100%" height="100%"
                              viewBox="0 0 187 188" fill="none" xmlns="http://www.w3.org/2000/svg">
                              <path
                                d="M8 .5h170.12a7.5 7.5 0 0 1 7.5 7.5v154.61a7.5 7.5 0 0 1-7.5 7.5H60.681a10.5 10.5 0 0 0-8.21 3.954l-7.86 9.858a9.5 9.5 0 0 1-7.427 3.578H8A7.5 7.5 0 0 1 .5 180V8A7.5 7.5 0 0 1 8 .5Z"
                                stroke="currentColor" stroke-width="1" />
                            </svg></div>
                        </div>
                        <div class="helmet-grid-item-img-w">
                          <div class="helmet-grid-item-img-helmet-w"><img
                              src="${item.src}"
                              loading="lazy" alt="${item.name}"
                              class="helmet-grid-item-img-helmet" /></div>
                        </div>
                      </div>
                      <div class="helmet-grid-item-text-w">
                        <h3 class="text-title-small-label text">${item.name}</h3>
                        <div class="helmet-grid-item-date-w">
                          <div class="text-title-small-label date">${item.year}</div>
                        </div>
                        <div class="helmet-grid-extender"><img
                            src="https://cdn.prod.website-files.com/67b5a02dc5d338960b17a7e9/67e41c00f127bc68e2462635_ln4-2-helm-mask-extender-grey-fade.png"
                            loading="lazy" sizes="100vw"
                            srcset="https://cdn.prod.website-files.com/67b5a02dc5d338960b17a7e9/67e41c00f127bc68e2462635_ln4-2-helm-mask-extender-grey-fade-p-500.png 500w, https://cdn.prod.website-files.com/67b5a02dc5d338960b17a7e9/67e41c00f127bc68e2462635_ln4-2-helm-mask-extender-grey-fade.png 669w"
                            alt="" class="helmet-grid-extender-img" /><img
                            src="https://cdn.prod.website-files.com/67b5a02dc5d338960b17a7e9/67e41235ad69136bdc861b67_ln4-2-helm-mask-extender-lime-fade.png"
                            loading="lazy" sizes="100vw"
                            srcset="https://cdn.prod.website-files.com/67b5a02dc5d338960b17a7e9/67e41235ad69136bdc861b67_ln4-2-helm-mask-extender-lime-fade-p-500.png 500w, https://cdn.prod.website-files.com/67b5a02dc5d338960b17a7e9/67e41235ad69136bdc861b67_ln4-2-helm-mask-extender-lime-fade.png 669w"
                            alt="" class="helmet-grid-extender-img is-overlay" /></div>
                      </div>
                    </div>
                  </div>`;
}

const nl = html.includes("\r\n") ? "\r\n" : "\n";
const startMarker = '<div data-helmet-grid="" role="list" class="helmet-grid w-dyn-items">';
const endMarker =
  `</div>${nl}              </div>${nl}              <div data-nav-theme-target="light" class="helmet-nav-theme-target"></div>`;
const startIdx = html.indexOf(startMarker);
const endIdx = html.indexOf(endMarker, startIdx);
if (startIdx < 0 || endIdx < 0) {
  console.error("markers not found", startIdx, endIdx);
  process.exit(1);
}

const newGrid =
  startMarker + nl + items.map(card).join(nl) + nl + "                ";
html = html.slice(0, startIdx) + newGrid + html.slice(endIdx);

html = html.replace(
  '<h2 data-anim-high="" split-text="lines" class="text-title-lg-mona">Helmets<br /></h2>',
  '<h2 data-anim-high="" split-text="lines" class="text-title-lg-mona">Moments<br /></h2>'
);

html = html.replace(
  /From his iconic\s+blobs to innovative one-off designs, Ben Schlicting has always been passionate about designing\s+innovative and\s+memorable helmets\./,
  "A collection of moments — from hard courts and summits to nights out and wins along the way."
);

fs.writeFileSync(path, html);
console.log("replaced grid with", items.length, "items");
