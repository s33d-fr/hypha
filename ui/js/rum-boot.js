// HYPHA se supervise lui-même : sur hypha.s33d.fr seulement, l'interface charge le script RUM de
// HYPHA avec le jeton public de l'application « Interface HYPHA ». Un serveur auto-hébergé ne charge
// rien : ses visites ne partent jamais chez S33D. Le RUM est une mesure d'audience : il ne part
// qu'avec l'accord du visiteur (bandeau de consentement, consentement-boot.js), dès l'accord donné.
(function () {
  if (location.hostname !== 'hypha.s33d.fr') return;
  // Dans l'application iOS ou Android, l'accord et la mesure sont ceux de l'application.
  if (document.documentElement.classList.contains('appli')) return;
  var charge = false;
  function charger() {
    if (charge) return;
    charge = true;
    var s = document.createElement('script');
    s.src = '/rum/hypha-rum.js';
    s.defer = true;
    s.setAttribute('data-token', 'pub55d7e919da017ec26f17fe9f1e431bde');  // jeton public RUM (lu par tout navigateur), gitleaks:allow
    s.setAttribute('data-service', 'hypha-ui');
    s.setAttribute('data-env', 'prod');
    s.setAttribute('data-version', '0.2.0');
    document.head.appendChild(s);
  }
  try {
    var c = JSON.parse(localStorage.getItem('s33d_cookie_consent'));
    if (c && c.v === 'necessary,analytics' && c.analytics === true) charger();
  } catch (e) { /* stockage indisponible : pas de mesure */ }
  document.addEventListener('s33d-cookie-consent', function (e) { if (e.detail && e.detail.analytics === true) charger(); });
})();
