// Thème et langue appliqués avant le premier rendu (script classique, sans module, compatible CSP).
(function () {
  // Application iOS ou Android (embed.js) : thème de l'appareil, langue de l'application, jamais l'accueil public.
  var appli = /\bHyphaApp\/[\d.]+ \(([a-z]{2})\)/.exec(navigator.userAgent);
  if (appli) {
    var racine = document.documentElement;
    var clair = window.matchMedia ? matchMedia('(prefers-color-scheme: light)') : null;
    var poser = function () { racine.setAttribute('data-theme', clair && clair.matches ? 'light' : 'dark'); };
    racine.classList.add('appli', 'attente');
    racine.setAttribute('data-appli-langue', appli[1]);
    racine.setAttribute('lang', appli[1]);
    racine.setAttribute('dir', appli[1] === 'ar' ? 'rtl' : 'ltr');
    poser();
    if (clair && clair.addEventListener) clair.addEventListener('change', poser);
    return;
  }
  try {
    var th = localStorage.getItem('hypha.theme');
    if (th === 'light' || th === 'dark') document.documentElement.setAttribute('data-theme', th);
    var lg = localStorage.getItem('hypha.lang');
    if (/^(fr|en|es|de|it|pt|pl|el|ar|zh|nl|sv|nb|cs|hu|ro|sk|hr|sl|tr|ja|ko)$/.test(lg || '')) {
      document.documentElement.setAttribute('lang', lg);
      document.documentElement.setAttribute('dir', lg === 'ar' ? 'rtl' : 'ltr');
    }
  } catch (e) { /* stockage indisponible : thème sombre par défaut */ }
  // Accueil écrit en HTML (site/accueils.mjs) : caché derrière l'attente habituelle (classe « attente », accueil.css)
  // quand la page va montrer autre chose. Aucun cookie de session n'est lisible ici : on s'appuie sur le repère posé
  // par main.js et sur les préférences que seule l'application connectée écrit.
  try {
    var langue = /^\/([a-z]{2})\/(index\.html)?$/.exec(location.pathname);
    var entree = langue || location.pathname === '/' || location.pathname === '/index.html';
    var garde = localStorage.getItem('hypha.lang');
    if (location.hostname !== 'hypha.s33d.fr' || !entree || /^#\//.test(location.hash) || /[?&]suite=/.test(location.search) ||
        localStorage.getItem('hypha.session') || localStorage.getItem('hypha.nav') !== null ||
        localStorage.getItem('hypha.refresh') !== null || localStorage.getItem('hypha.theme') !== null ||
        (garde && garde !== (langue ? langue[1] : 'fr')) ||
        (window.matchMedia && matchMedia('(display-mode: standalone)').matches)) {
      document.documentElement.classList.add('attente');
    }
  } catch (e) { /* stockage indisponible : l'accueil reste visible */ }
})();
