-- 017 : langue d'un abonnement aux notifications push, ouverte aux vingt-deux langues de l'interface
-- (fr, en, es, de, it, pt, pl, el, ar, zh, nl, sv, nb, cs, hu, ro, sk, hr, sl, tr, ja, ko). Rejouable.
-- Élargit seulement la contrainte : aucune ligne existante ne peut la violer. À jouer AVANT le code qui
-- propose les douze nouvelles langues. Exécuté par hypha_owner.
SET search_path = hypha;

ALTER TABLE push_subscriptions DROP CONSTRAINT IF EXISTS push_subscriptions_lang_check;
ALTER TABLE push_subscriptions ADD CONSTRAINT push_subscriptions_lang_check
    CHECK (lang IN ('fr', 'en', 'es', 'de', 'it', 'pt', 'pl', 'el', 'ar', 'zh',
                    'nl', 'sv', 'nb', 'cs', 'hu', 'ro', 'sk', 'hr', 'sl', 'tr', 'ja', 'ko'));
