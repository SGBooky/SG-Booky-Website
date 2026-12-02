/**
 * Ben signature scroll/play draw — rebinds after Taxi page swaps.
 */
(function () {
  if (window.__benSignatureDrawModule) return;
  window.__benSignatureDrawModule = true;

  var SIG_URL = "/images/ben-signature-lime@4x.png?v=blue2";
  var ORDER_URL = "/images/ben-signature-preview-order.png";
  var W = 1512;
  var H = 740;
  var assets = null;
  var assetsPromise = null;
  var rafId = 0;
  var generation = 0;

  function clamp(n, min, max) {
    return Math.min(max, Math.max(min, n));
  }

  function vpPos(token, vh) {
    if (token === "center") return vh * 0.5;
    if (token === "bottom") return vh;
    if (token && token.endsWith("%")) return vh * (parseFloat(token) / 100);
    return 0;
  }

  function elPos(token, rect) {
    if (token === "bottom") return rect.bottom;
    if (token === "center") return (rect.top + rect.bottom) / 2;
    return rect.top;
  }

  function scrollProgress(triggerEl, startSpec, endSpec) {
    var rect = triggerEl.getBoundingClientRect();
    var vh = window.innerHeight || document.documentElement.clientHeight;
    var startParts = (startSpec || "top bottom").trim().split(/\s+/);
    var endParts = (endSpec || "bottom top").trim().split(/\s+/);
    var startDelta = elPos(startParts[0], rect) - vpPos(startParts[1], vh);
    var endDelta = elPos(endParts[0], rect) - vpPos(endParts[1], vh);
    if (Math.abs(endDelta - startDelta) < 1) return 0;
    return clamp((0 - startDelta) / (endDelta - startDelta), 0, 1);
  }

  function loadImage(src) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      img.onload = function () { resolve(img); };
      img.onerror = reject;
      img.src = src;
    });
  }

  function ensureAssets() {
    if (assets) return Promise.resolve(assets);
    if (assetsPromise) return assetsPromise;
    assetsPromise = Promise.all([loadImage(SIG_URL), loadImage(ORDER_URL)]).then(function (imgs) {
      var probe = document.createElement("canvas");
      probe.width = W;
      probe.height = H;
      var pctx = probe.getContext("2d", { willReadFrequently: true });
      pctx.drawImage(imgs[0], 0, 0, W, H);
      var sigData = pctx.getImageData(0, 0, W, H);
      pctx.clearRect(0, 0, W, H);
      pctx.drawImage(imgs[1], 0, 0, W, H);
      var orderData = pctx.getImageData(0, 0, W, H);
      assets = { sigData: sigData, orderData: orderData };
      return assets;
    });
    return assetsPromise;
  }

  function makeDrawer(canvas, sigData, orderData) {
    var ctx = canvas.getContext("2d", { alpha: true });
    var out = ctx.createImageData(W, H);
    var buf = out.data;
    var sig = sigData.data;
    var order = orderData.data;
    var lastThr = -1;
    function paint(progress) {
      var p = clamp(progress, 0, 1);
      var thr = p <= 0 ? 0 : p >= 1 ? 255 : (p * 255 + 0.5) | 0;
      if (thr === lastThr) return;
      lastThr = thr;
      if (thr <= 0) {
        ctx.clearRect(0, 0, W, H);
        return;
      }
      var n = W * H;
      for (var pxl = 0, i = 0; pxl < n; pxl++, i += 4) {
        var o = order[i];
        if (o > 0 && o <= thr) {
          buf[i] = sig[i];
          buf[i + 1] = sig[i + 1];
          buf[i + 2] = sig[i + 2];
          buf[i + 3] = sig[i + 3];
        } else {
          buf[i] = 0; buf[i + 1] = 0; buf[i + 2] = 0; buf[i + 3] = 0;
        }
      }
      ctx.putImageData(out, 0, 0);
    }
    return { paint: paint };
  }

  function isInView(el) {
    var rect = el.getBoundingClientRect();
    var vh = window.innerHeight || document.documentElement.clientHeight;
    if (rect.width < 2 || rect.height < 2) return false;
    return rect.bottom > vh * 0.08 && rect.top < vh * 0.92;
  }

  function bindCanvases(sigData, orderData) {
    var scrollDrawers = [];
    document.querySelectorAll("[data-ben-signature-draw]").forEach(function (canvas) {
      scrollDrawers.push({
        drawer: makeDrawer(canvas, sigData, orderData),
        trigger: canvas.getAttribute("data-sig-trigger") || ".hero-rive-tracker",
        start: canvas.getAttribute("data-sig-start") || "top center",
        end: canvas.getAttribute("data-sig-end") || "bottom 80%",
        last: -1
      });
    });
    var playDrawers = [];
    document.querySelectorAll("[data-ben-signature-play]").forEach(function (canvas) {
      var drawer = makeDrawer(canvas, sigData, orderData);
      drawer.paint(0);
      playDrawers.push({
        observeEl: canvas.closest(".footer-rive-w") || canvas.closest(".footer-statement-w") || canvas,
        drawer: drawer,
        playing: false,
        done: false,
        startTime: 0,
        dur: 2800
      });
    });
    return { scrollDrawers: scrollDrawers, playDrawers: playDrawers };
  }

  function startLoop(drawers, gen) {
    function playOnce(item, now) {
      if (item.done) return;
      if (!item.playing) {
        item.playing = true;
        item.startTime = now || performance.now();
      }
      var t = clamp(((now || performance.now()) - item.startTime) / item.dur, 0, 1);
      item.drawer.paint(t);
      if (t >= 1) { item.done = true; item.playing = false; }
    }
    function tick(now) {
      if (gen !== generation) return;
      drawers.scrollDrawers.forEach(function (item) {
        var trigger = document.querySelector(item.trigger);
        if (!trigger) return;
        var p = scrollProgress(trigger, item.start, item.end);
        var q = Math.round(p * 1000) / 1000;
        if (q === item.last) return;
        item.last = q;
        item.drawer.paint(q);
      });
      drawers.playDrawers.forEach(function (item) {
        if (item.done) return;
        if (item.playing || isInView(item.observeEl)) playOnce(item, now);
      });
      rafId = requestAnimationFrame(tick);
    }
    if (rafId) cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(tick);
  }

  function rebind() {
    generation += 1;
    var gen = generation;
    ensureAssets().then(function (a) {
      if (gen !== generation) return;
      startLoop(bindCanvases(a.sigData, a.orderData), gen);
    }).catch(function (err) {
      console.error("Ben signature draw failed to load", err);
    });
  }

  window.benRebindSignatureDraw = rebind;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", rebind);
  else rebind();
  window.addEventListener("page-transition-end", function () {
    setTimeout(rebind, 80);
    setTimeout(rebind, 700);
  });
})();
