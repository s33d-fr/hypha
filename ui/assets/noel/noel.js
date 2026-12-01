/* s3:noel — Décor de Noël des sites S33D (source unique : MARQUE/socle-donnees/noel.js).
   Du 20 novembre au 6 janvier, comme www.s33d.fr : guirlande lumineuse sous la barre, étoile et neige
   sur la tuile du logo, flocons dans les zones de nuit. Pas de sapin ni de refonte : le décor se pose
   sur la coque existante et ne prend aucun clic. Chaque chargement tire son ambiance.
   ?noel=0 retire le décor, ?noel=1 le pose hors saison, ?noel=<ambiance> impose une ambiance
   (tradition, givre, nordique, multicolore, nuit-d-or). Sous prefers-reduced-motion : pas de neige
   qui tombe, guirlande allumée sans clignoter.
   Cibles par défaut (socle) : .s3-barre, .s3-logo-mark, .s3-zone-nuit et .s3-etoiles. Un site à part (HYPHA) les
   change par window.S33DNoel.poser({ barre, logo, nuit }) après son rendu. */
(function () {
  "use strict";
  if (window.S33DNoel) return;
  var q = /[?&]noel=([a-z0-9-]+)/i.exec(location.search || "");
  var force = q ? q[1].toLowerCase() : "";
  var d = new Date(), mo = d.getMonth(), j = d.getDate();
  var saison = (mo === 10 && j >= 20) || mo === 11 || (mo === 0 && j <= 6);
  var actif = force !== "0" && (saison || !!force);
  var AMB = {
    tradition: ["#ffd696", "#ff4a5a", "#ffc23c", "#ff4a5a"],
    givre: ["#e0f2ff", "#8fc8ff", "#b9a6ff", "#ffffff"],
    nordique: ["#fff1dc", "#ff3c4a", "#f4f4ff", "#ff3c4a"],
    multicolore: ["#ff5050", "#ffc83c", "#46de78", "#50a0ff", "#cc68ff"],
    "nuit-d-or": ["#ffcc70", "#ffe8a4", "#ffb347", "#fff0c8"]
  };
  var noms = Object.keys(AMB);
  var nom = AMB[force] ? force : noms[Math.floor(Math.random() * noms.length)];
  var couleurs = AMB[nom];
  var mode = ["chenillard", "scintillement", "vague", "alternance"][Math.floor(Math.random() * 4)];
  var calme = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var svgNS = "http://www.w3.org/2000/svg";

  function retard(i) {
    if (mode === "chenillard") return (i * 0.12) % 1.6;
    if (mode === "vague") return (i * 0.09) % 2.8;
    if (mode === "alternance") return i % 2 ? 1.1 : 0;
    return (Math.sin(i * 12.9898) * 43758.5453 % 1 + 1) % 1 * 2.4;
  }

  /* Guirlande : un fil en festons sous la barre, une ampoule tous les 34 px. */
  function guirlande(b) {
    if (b.querySelector(":scope > .s3-guirlande")) return;
    var g = document.createElement("div");
    g.className = "s3-guirlande";
    g.setAttribute("aria-hidden", "true");
    b.appendChild(g);
    var poser = function () {
      while (g.firstChild) g.removeChild(g.firstChild);
      var w = b.clientWidth;
      if (!w) return;
      var pas = w < 520 ? 28 : 34, feston = pas * 6;
      var svg = document.createElementNS(svgNS, "svg");
      svg.setAttribute("width", w);
      svg.setAttribute("height", "24");
      svg.setAttribute("viewBox", "0 0 " + w + " 24");
      var chemin = "M0 2";
      for (var x = 0; x < w; x += feston) chemin += " Q" + (x + feston / 2) + " 16 " + (x + feston) + " 2";
      var fil = document.createElementNS(svgNS, "path");
      fil.setAttribute("d", chemin);
      fil.setAttribute("class", "s3-guirlande-fil");
      svg.appendChild(fil);
      g.appendChild(svg);
      for (var i = 0, px = pas / 2; px < w; i++, px += pas) {
        var t = (px % feston) / feston;
        var a = document.createElement("i");
        a.style.left = px + "px";
        a.style.top = (2 + 28 * t * (1 - t)) + "px";
        a.style.setProperty("--c", couleurs[i % couleurs.length]);
        a.style.animationDelay = (-retard(i)).toFixed(2) + "s";
        g.appendChild(a);
      }
    };
    poser();
    var rt = null;
    window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(poser, 180); });
  }

  /* Neige : un canevas derrière le contenu de chaque zone de nuit, en pause hors écran. */
  function neige(z) {
    if (calme || z.querySelector(":scope > .s3-neige")) return;
    var c = document.createElement("canvas");
    c.className = "s3-neige";
    c.setAttribute("aria-hidden", "true");
    z.appendChild(c);
    var ctx = c.getContext("2d");
    if (!ctx) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1), W = 0, H = 0, flocons = [], vu = true, raf = 0;
    var vent = (Math.random() - 0.5) * 0.5;
    var taille = function () {
      W = z.clientWidth; H = z.clientHeight;
      c.width = Math.round(W * dpr); c.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var n = Math.max(30, Math.min(160, Math.round(W * H / 9000)));
      flocons = [];
      for (var i = 0; i < n; i++) flocons.push(nouveau(true));
    };
    var nouveau = function (partout) {
      var r = Math.random();
      return { x: Math.random() * W, y: partout ? Math.random() * H : -6, r: 0.8 + r * r * 2.6,
               v: 0.25 + Math.random() * 0.8, ph: Math.random() * 6.283, a: 0.35 + Math.random() * 0.5 };
    };
    var image = function (t) {
      raf = 0;
      if (!vu || document.hidden) return;
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < flocons.length; i++) {
        var f = flocons[i];
        f.y += f.v * (0.6 + f.r / 3.4);
        f.x += vent * f.v + Math.sin(t / 1400 + f.ph) * 0.25;
        if (f.y > H + 6 || f.x < -10 || f.x > W + 10) { flocons[i] = nouveau(false); continue; }
        ctx.globalAlpha = f.a;
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, 6.283);
        ctx.fill();
      }
      raf = requestAnimationFrame(image);
    };
    var relancer = function () { if (!raf && vu && !document.hidden) raf = requestAnimationFrame(image); };
    taille();
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (e) { vu = e[0].isIntersecting; relancer(); }).observe(z);
    }
    document.addEventListener("visibilitychange", relancer);
    var rt = null;
    window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { taille(); relancer(); }, 200); });
    relancer();
  }

  function poser(cibles) {
    if (!actif) return;
    cibles = cibles || {};
    var html = document.documentElement;
    html.classList.add("s3-noel", "s3-noel-" + nom);
    document.querySelectorAll(cibles.barre || ".s3-barre").forEach(guirlande);
    document.querySelectorAll(cibles.logo || ".s3-logo-mark").forEach(function (l) { l.classList.add("s3-noel-logo"); });
    document.querySelectorAll(cibles.nuit || ".s3-zone-nuit, .s3-etoiles").forEach(neige);
  }

  window.S33DNoel = { actif: actif, ambiance: nom, poser: poser };
  if (!actif) return;
  var auto = document.currentScript && document.currentScript.getAttribute("data-noel-auto") === "0";
  if (auto) return;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { poser(); });
  else poser();
})();
