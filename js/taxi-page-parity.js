/**
 * After Taxi page swaps, re-apply the same Hall of Fame cascade as
 * https://sg-booky.com/ (original gold-v3 ZZ) and rebind signature draw.
 */
(function () {
  if (window.__benTaxiPageParity) return;
  window.__benTaxiPageParity = true;

  function pageName() {
    var el = document.querySelector("[data-page]");
    return el ? el.getAttribute("data-page") : "";
  }

  function gsapApi() {
    return window.gsap || null;
  }

  function scrollTriggerApi() {
    if (window.ScrollTrigger) return window.ScrollTrigger;
    if (window.gsap && window.gsap.ScrollTrigger) return window.gsap.ScrollTrigger;
    return null;
  }

  /** Exact behavior of lando.gold-v3 ZZ/HZ — matches live sg-booky.com */
  function reapplyHelmetCascade() {
    var grid = document.querySelector("[data-helmet-grid]");
    var gsap = gsapApi();
    var ST = scrollTriggerApi();
    if (!grid || !gsap || !ST) return;

    // HZ
    ST.getAll().forEach(function (t) {
      if (t.trigger === grid) t.kill();
    });
    var all = grid.querySelectorAll(".helmet-grid-item-w");
    if (all.length) gsap.set(all, { clearProps: "y" });

    // ZZ (same selectors/math as original bundle)
    if (!all.length) return;
    var gap = 5;
    var cols = [[], [], [], []];
    Array.prototype.forEach.call(all, function (el, i) {
      cols[i % 4].push(el);
    });
    cols.forEach(function (col, c) {
      if (c > 0) gsap.set(col, { y: c * gap + "rem" });
    });
    cols.forEach(function (col, c) {
      if (c > 0) {
        gsap.to(col, {
          y: 0,
          ease: "none",
          scrollTrigger: {
            trigger: grid,
            start: "top bottom",
            end: "bottom top",
            scrub: true
          }
        });
      }
    });

    ST.refresh(true);
    if (typeof ST.update === "function") ST.update();
  }

  function syncHeroSignatureImages() {
    var gsap = gsapApi();
    var imgs = document.querySelectorAll('[data-hero-anim="img"]');
    if (!imgs.length) return;
    if (gsap) gsap.set(imgs, { autoAlpha: 1, y: 0, clearProps: "visibility" });
  }

  function refreshScroll() {
    var ST = scrollTriggerApi();
    if (!ST) return;
    try {
      ST.refresh(true);
      if (typeof ST.update === "function") ST.update();
    } catch (err) {
      /* ignore */
    }
  }

  function restoreHome() {
    reapplyHelmetCascade();
    syncHeroSignatureImages();
    refreshScroll();
    if (typeof window.benRebindSignatureDraw === "function") {
      window.benRebindSignatureDraw();
    }
  }

  function restoreAny() {
    if (pageName() === "home") {
      restoreHome();
      return;
    }
    refreshScroll();
    if (typeof window.benRebindSignatureDraw === "function") {
      window.benRebindSignatureDraw();
    }
  }

  window.benRestorePageParity = restoreAny;

  window.addEventListener("page-transition-end", function () {
    setTimeout(restoreAny, 80);
    setTimeout(restoreAny, 600);
    setTimeout(restoreAny, 1400);
  });
})();
