// Interface ouverte dans l'application iOS ou Android de HYPHA : theme-boot.js reconnaît l'agent « HyphaApp/<version>
// (<langue>) » et pose la classe « appli ». L'application fournit la navigation, le thème, la langue et la session ;
// l'interface n'affiche donc que la page, et rien qui parle d'argent (règles d'achat des magasins).
export const EMBED = document.documentElement.classList.contains('appli');

// Vues sans objet dans l'application : la formule et le profil (réglages de l'application).
const SANS_OBJET = ['billing', 'profile'];
export function embedHidden(view) { return EMBED && SANS_OBJET.includes(view); }

// Session refusée : l'application intercepte cette adresse, ferme la vue et repasse par sa propre connexion.
export function embedSessionLost() { location.href = 'fr.s33d.hypha.vue://session'; }
