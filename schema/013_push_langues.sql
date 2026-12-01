-- 013 : langue d'un abonnement aux notifications push, ouverte aux dix langues de l'interface
-- (fr, en, es, de, it, pt, pl, el, ar, zh). Rejouable.
SET search_path = hypha;

ALTER TABLE push_subscriptions DROP CONSTRAINT IF EXISTS push_subscriptions_lang_check;
ALTER TABLE push_subscriptions ADD CONSTRAINT push_subscriptions_lang_check
    CHECK (lang IN ('fr', 'en', 'es', 'de', 'it', 'pt', 'pl', 'el', 'ar', 'zh'));
