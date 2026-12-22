(function () {
  var btn = document.getElementById("tpBook"), sec = document.getElementById("reserva");
  if (!btn || !sec) return;
  var cargado = false;
  btn.setAttribute("aria-controls", "reserva");
  btn.setAttribute("aria-expanded", "false");
  btn.addEventListener("click", function (e) {
    // Ctrl/Cmd/Mayús o botón central: respetar "abrir en otra pestaña".
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
    e.preventDefault();
    sec.hidden = false;
    btn.setAttribute("aria-expanded", "true");
    if (!cargado) {
      cargado = true;
      var s = document.createElement("script");
      s.async = true;
      s.src = sec.getAttribute("data-loader");
      s.onerror = function () {
        // Sin widget: dejar a mano el enlace de siempre.
        var f = sec.querySelector(".tp-book-frame");
        var a = document.createElement("a");
        a.className = "btn btn-primary";
        a.href = btn.href; a.target = "_blank"; a.rel = "noopener";
        a.textContent = btn.textContent;
        f.textContent = ""; f.appendChild(a);
      };
      document.body.appendChild(s);
    }
    var h = sec.querySelector("h2");
    if (h) h.focus({ preventScroll: true });
    var quieto = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    sec.scrollIntoView({ behavior: quieto ? "auto" : "smooth", block: "start" });
  });
})();
