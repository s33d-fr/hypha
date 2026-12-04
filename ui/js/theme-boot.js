// Thème et langue appliqués avant le premier rendu (script classique, sans module, compatible CSP).
(function () {
  try {
    var th = localStorage.getItem('hypha.theme');
    if (th === 'light' || th === 'dark') document.documentElement.setAttribute('data-theme', th);
    var lg = localStorage.getItem('hypha.lang');
    if (/^(fr|en|es|de|it|pt|pl|el|ar|zh|nl|sv|nb|cs|hu|ro|sk|hr|sl|tr|ja|ko)$/.test(lg || '')) {
      document.documentElement.setAttribute('lang', lg);
      document.documentElement.setAttribute('dir', lg === 'ar' ? 'rtl' : 'ltr');
    }
  } catch (e) { /* stockage indisponible : thème sombre par défaut */ }
})();
