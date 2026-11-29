/**
 * Business Enquiries / Email copy.
 * Document-level capture survives Taxi page swaps.
 * Uses execCommand on http://LAN-IP (clipboard API needs HTTPS).
 */
(function () {
  if (window.__benCopyEmailBound) return;
  window.__benCopyEmailBound = true;

  var DEFAULT_EMAIL = "bbschlicting@gmail.com";
  var timers = typeof WeakMap === "function" ? new WeakMap() : null;

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.cssText = "position:fixed;left:-9999px;top:0;opacity:0;";
      document.body.appendChild(ta);
      ta.focus();
      ta.select();
      ta.setSelectionRange(0, text.length);
      var ok = false;
      try {
        ok = document.execCommand("copy");
      } catch (err) {
        ok = false;
      }
      document.body.removeChild(ta);
      if (ok) resolve();
      else reject(new Error("copy failed"));
    });
  }

  function flashCopied(link) {
    if (timers) {
      var prev = timers.get(link);
      if (prev) window.clearTimeout(prev);
    }

    if (link.querySelector(".btn-copy-feedback")) {
      link.classList.add("is-email-copied");
      var id = window.setTimeout(function () {
        link.classList.remove("is-email-copied");
      }, 1600);
      if (timers) timers.set(link, id);
      return;
    }

    var label = link.querySelector("[data-copy-email-label]") || link.querySelector(".btn-text");
    if (!label) return;
    var original = label.getAttribute("data-original-label") || label.textContent.trim() || "Email";
    label.setAttribute("data-original-label", original);
    label.textContent = "Copied";
    var id2 = window.setTimeout(function () {
      label.textContent = original;
    }, 1600);
    if (timers) timers.set(link, id2);
  }

  document.addEventListener(
    "click",
    function (event) {
      var link =
        event.target && event.target.closest
          ? event.target.closest("[data-copy-email]")
          : null;
      if (!link) return;
      event.preventDefault();
      event.stopPropagation();
      var email = (link.getAttribute("data-copy-email") || DEFAULT_EMAIL).trim();
      flashCopied(link);
      copyText(email).catch(function () {
        window.location.href = "mailto:" + email;
      });
    },
    true
  );
})();
