// Bandeau de consentement aux cookies de S33D, sur hypha.s33d.fr seulement : un serveur auto-hébergé ne charge
// rien et n'appelle jamais S33D. Deux catégories : les cookies nécessaires (session, langue, thème) et la mesure
// d'audience (RUM de l'interface, chargé par rum-boot.js seulement après accord). Le lien mène à la page de
// confidentialité de la langue de la page ; S33DCookies.open() rouvre le bandeau (pied de page).
(function () {
  if (location.hostname !== 'hypha.s33d.fr') return;
  // Dans l'application iOS ou Android, l'accord et la mesure sont ceux de l'application.
  if (document.documentElement.classList.contains('appli')) return;
  // Lien « Cookies » des pages de documentation (caché par défaut) : visible et actif ici seulement.
  function liens() {
    document.querySelectorAll('[data-s33d-cookies]').forEach(function (a) {
      a.hidden = false;
      a.addEventListener('click', function (e) { e.preventDefault(); if (window.S33DCookies) window.S33DCookies.open(); });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', liens); else liens();
  var l = (document.documentElement.getAttribute('lang') || 'fr').slice(0, 2).toLowerCase();
  var politique = l === 'fr' ? '/confidentialite/' : (l === 'en' ? '/en/privacy/' : '/' + l + '/privacy/');
  var s = document.createElement('script');
  s.src = 'https://api.s33d.fr/v1/cookies/widget.js?categories=necessary,analytics&policy_url=' + encodeURIComponent(politique);
  s.defer = true;
  document.head.appendChild(s);
})();
