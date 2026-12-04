#!/usr/bin/env python3
"""Pages publiques de HYPHA : documentation, vidéos, FAQ, tarifs, pages légales, dans les 22 langues de l'interface.

    python3 site/build.py            # écrit les pages dans ui/ (docs/, en/, tarifs/…), sitemap.xml et robots.txt

Sources : site/pages/<langue>/*.md (en-tête « --- clé: valeur --- », puis Markdown réduit).
Bibliothèque standard seulement, aucun service extérieur : le résultat est versionné dans ui/ et
livré tel quel par Jenkins. Les vidéos ne sont pas dans le dépôt : elles sont servies sous /media/
(site/videos/publier-medias.sh).
"""
import html
import json
import os
import re
import sys
from datetime import date

ICI = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(os.path.dirname(ICI), "ui")
SITE = "https://hypha.s33d.fr"
# Lien du pied qui rouvre le bandeau de consentement (caché : js/consentement-boot.js ne le montre que sur
# hypha.s33d.fr, un auto-hébergé n'a pas ce bandeau).
COOKIES = {"fr": "Cookies", "en": "Cookies", "es": "Cookies", "de": "Cookies", "it": "Cookie", "pt": "Cookies",
           "pl": "Pliki cookie", "el": "Cookies", "ar": "ملفات تعريف الارتباط", "zh": "Cookie",
           "nl": "Cookies",
           "sv": "Cookies",
           "nb": "Informasjonskapsler",
           "cs": "Cookies",
           "hu": "Sütik",
           "ro": "Cookie-uri",
           "sk": "Cookies",
           "hr": "Kolačići",
           "sl": "Piškotki",
           "tr": "Çerezler",
           "ja": "クッキー",
           "ko": "쿠키"}
LANGS = ("fr", "en", "es", "de", "it", "pt", "pl", "el", "ar", "zh",
         "nl", "sv", "nb", "cs", "hu", "ro", "sk", "hr", "sl", "tr", "ja", "ko")
NOMS = {"fr": "Français", "en": "English", "es": "Español", "de": "Deutsch", "it": "Italiano", "pt": "Português",
        "pl": "Polski", "el": "Ελληνικά", "ar": "العربية", "zh": "中文",
        "nl": "Nederlands", "sv": "Svenska", "nb": "Norsk", "cs": "Čeština", "hu": "Magyar", "ro": "Română", "sk": "Slovenčina", "hr": "Hrvatski", "sl": "Slovenščina", "tr": "Türkçe", "ja": "日本語", "ko": "한국어"}
LOCALES_OG = {"fr": "fr_FR", "en": "en_GB", "es": "es_ES", "de": "de_DE", "it": "it_IT", "pt": "pt_PT", "pl": "pl_PL",
              "el": "el_GR", "ar": "ar_AR", "zh": "zh_CN",
              "nl": "nl_NL", "sv": "sv_SE", "nb": "nb_NO", "cs": "cs_CZ", "hu": "hu_HU", "ro": "ro_RO", "sk": "sk_SK", "hr": "hr_HR", "sl": "sl_SI", "tr": "tr_TR", "ja": "ja_JP", "ko": "ko_KR"}

TXT = {
    "fr": {
        "skip": "Aller au contenu", "docs": "Documentation", "pricing": "Tarifs", "faq": "FAQ", "login": "Se connecter",
        "by": "par S33D", "other": "English", "other_code": "EN", "menu": "Sommaire de la documentation",
        "home": "Accueil", "prev": "Précédent", "next": "Suivant", "updated": "Mise à jour : {d}",
        "foot_product": "HYPHA, un produit de S33D. Service hébergé en France, sur l'infrastructure en propre de S33D.",
        "legal": "Mentions légales", "terms": "Conditions de vente", "privacy": "Confidentialité", "copy": "Copier",
        "copied": "Copié", "transcript": "Ce que montre la vidéo", "video_fallback": "Votre navigateur ne lit pas cette vidéo.",
        "download": "Télécharger la vidéo (MP4)",
    },
    "en": {
        "skip": "Skip to content", "docs": "Documentation", "pricing": "Pricing", "faq": "FAQ", "login": "Sign in",
        "by": "by S33D", "other": "Français", "other_code": "FR", "menu": "Documentation contents",
        "home": "Home", "prev": "Previous", "next": "Next", "updated": "Updated: {d}",
        "foot_product": "HYPHA, a S33D product. Hosted in France, on S33D's own infrastructure.",
        "legal": "Legal notice", "terms": "Terms of sale", "privacy": "Privacy", "copy": "Copy",
        "copied": "Copied", "transcript": "What the video shows", "video_fallback": "Your browser cannot play this video.",
        "download": "Download the video (MP4)",
    },
}

# Sections de la documentation, dans l'ordre du sommaire ; chaque page déclare la sienne (section:).
TXT["es"] = {"skip": "Ir al contenido", "docs": "Documentación", "pricing": "Precios", "faq": "Preguntas frecuentes", "login": "Iniciar sesión", "by": "de S33D", "menu": "Índice de la documentación", "home": "Inicio", "prev": "Anterior", "next": "Siguiente", "updated": "Actualizado: {d}", "foot_product": "HYPHA, un producto de S33D. Alojado en Francia, en la infraestructura propia de S33D.", "legal": "Aviso legal", "terms": "Condiciones de venta", "privacy": "Privacidad", "copy": "Copiar", "copied": "Copiado", "transcript": "Lo que muestra el vídeo", "video_fallback": "Tu navegador no puede reproducir este vídeo.", "download": "Descargar el vídeo (MP4)", "langue": "Idioma"}
TXT["de"] = {"skip": "Zum Inhalt springen", "docs": "Dokumentation", "pricing": "Preise", "faq": "FAQ", "login": "Anmelden", "by": "von S33D", "menu": "Inhalt der Dokumentation", "home": "Startseite", "prev": "Zurück", "next": "Weiter", "updated": "Aktualisiert: {d}", "foot_product": "HYPHA, ein Produkt von S33D. In Frankreich gehostet, auf der eigenen Infrastruktur von S33D.", "legal": "Impressum", "terms": "Verkaufsbedingungen", "privacy": "Datenschutz", "copy": "Kopieren", "copied": "Kopiert", "transcript": "Was das Video zeigt", "video_fallback": "Ihr Browser kann dieses Video nicht abspielen.", "download": "Video herunterladen (MP4)", "langue": "Sprache"}
TXT["it"] = {"skip": "Vai al contenuto", "docs": "Documentazione", "pricing": "Prezzi", "faq": "FAQ", "login": "Accedi", "by": "di S33D", "menu": "Indice della documentazione", "home": "Home", "prev": "Precedente", "next": "Successiva", "updated": "Aggiornato: {d}", "foot_product": "HYPHA, un prodotto di S33D. Ospitato in Francia, sull’infrastruttura propria di S33D.", "legal": "Note legali", "terms": "Condizioni di vendita", "privacy": "Privacy", "copy": "Copia", "copied": "Copiato", "transcript": "Cosa mostra il video", "video_fallback": "Il tuo browser non riesce a riprodurre questo video.", "download": "Scarica il video (MP4)", "langue": "Lingua"}
TXT["pt"] = {"skip": "Ir para o conteúdo", "docs": "Documentação", "pricing": "Preços", "faq": "Perguntas frequentes", "login": "Iniciar sessão", "by": "da S33D", "menu": "Índice da documentação", "home": "Início", "prev": "Anterior", "next": "Seguinte", "updated": "Atualizado: {d}", "foot_product": "HYPHA, um produto da S33D. Alojado em França, na infraestrutura própria da S33D.", "legal": "Informação legal", "terms": "Condições de venda", "privacy": "Privacidade", "copy": "Copiar", "copied": "Copiado", "transcript": "O que o vídeo mostra", "video_fallback": "O seu navegador não consegue reproduzir este vídeo.", "download": "Transferir o vídeo (MP4)", "langue": "Idioma"}
TXT["pl"] = {"skip": "Przejdź do treści", "docs": "Dokumentacja", "pricing": "Cennik", "faq": "FAQ", "login": "Zaloguj się", "by": "od S33D", "menu": "Spis treści dokumentacji", "home": "Strona główna", "prev": "Poprzednia", "next": "Następna", "updated": "Aktualizacja: {d}", "foot_product": "HYPHA, produkt S33D. Hostowany we Francji, na własnej infrastrukturze S33D.", "legal": "Nota prawna", "terms": "Warunki sprzedaży", "privacy": "Prywatność", "copy": "Kopiuj", "copied": "Skopiowano", "transcript": "Co pokazuje film", "video_fallback": "Twoja przeglądarka nie odtworzy tego filmu.", "download": "Pobierz film (MP4)", "langue": "Język"}
TXT["el"] = {"skip": "Μετάβαση στο περιεχόμενο", "docs": "Τεκμηρίωση", "pricing": "Τιμές", "faq": "Συχνές ερωτήσεις", "login": "Σύνδεση", "by": "από την S33D", "menu": "Περιεχόμενα της τεκμηρίωσης", "home": "Αρχική", "prev": "Προηγούμενη", "next": "Επόμενη", "updated": "Ενημέρωση: {d}", "foot_product": "HYPHA, ένα προϊόν της S33D. Φιλοξενείται στη Γαλλία, στη δική της υποδομή της S33D.", "legal": "Νομική σημείωση", "terms": "Όροι πώλησης", "privacy": "Απόρρητο", "copy": "Αντιγραφή", "copied": "Αντιγράφηκε", "transcript": "Τι δείχνει το βίντεο", "video_fallback": "Το πρόγραμμα περιήγησής σας δεν μπορεί να αναπαράγει αυτό το βίντεο.", "download": "Λήψη του βίντεο (MP4)", "langue": "Γλώσσα"}
TXT["ar"] = {"skip": "الانتقال إلى المحتوى", "docs": "الوثائق", "pricing": "الأسعار", "faq": "الأسئلة الشائعة", "login": "تسجيل الدخول", "by": "من S33D", "menu": "فهرس الوثائق", "home": "الرئيسية", "prev": "السابق", "next": "التالي", "updated": "آخر تحديث: {d}", "foot_product": "HYPHA، منتج من S33D. مستضاف في فرنسا على البنية التحتية الخاصة بـ S33D.", "legal": "إشعار قانوني", "terms": "شروط البيع", "privacy": "الخصوصية", "copy": "نسخ", "copied": "تم النسخ", "transcript": "ما يعرضه الفيديو", "video_fallback": "لا يستطيع متصفحك تشغيل هذا الفيديو.", "download": "تنزيل الفيديو (MP4)", "langue": "اللغة"}
TXT["zh"] = {"skip": "跳到内容", "docs": "文档", "pricing": "价格", "faq": "常见问题", "login": "登录", "by": "S33D 出品", "menu": "文档目录", "home": "首页", "prev": "上一页", "next": "下一页", "updated": "更新于：{d}", "foot_product": "HYPHA，S33D 的产品。托管于法国，运行在 S33D 自有的基础设施上。", "legal": "法律声明", "terms": "销售条款", "privacy": "隐私", "copy": "复制", "copied": "已复制", "transcript": "视频内容", "video_fallback": "您的浏览器无法播放此视频。", "download": "下载视频（MP4）", "langue": "语言"}
TXT["nl"] = {"skip": "Naar de inhoud", "docs": "Documentatie", "pricing": "Prijzen", "faq": "FAQ", "login": "Aanmelden", "by": "door S33D", "menu": "Inhoudsopgave van de documentatie", "home": "Home", "prev": "Vorige", "next": "Volgende", "updated": "Bijgewerkt: {d}", "foot_product": "HYPHA, een product van S33D. Gehoste dienst in Frankrijk, op de eigen infrastructuur van S33D.", "legal": "Juridische vermeldingen", "terms": "Verkoopvoorwaarden", "privacy": "Privacy", "copy": "Kopiëren", "copied": "Gekopieerd", "transcript": "Wat de video laat zien", "video_fallback": "Je browser kan deze video niet afspelen.", "download": "Video downloaden (MP4)", "langue": "Taal"}
TXT["sv"] = {"skip": "Gå till innehållet", "docs": "Dokumentation", "pricing": "Priser", "faq": "Vanliga frågor", "login": "Logga in", "by": "av S33D", "menu": "Innehåll i dokumentationen", "home": "Startsida", "prev": "Föregående", "next": "Nästa", "updated": "Uppdaterad: {d}", "foot_product": "HYPHA, en produkt från S33D. Hostad tjänst i Frankrike, på S33D:s egen infrastruktur.", "legal": "Juridisk information", "terms": "Försäljningsvillkor", "privacy": "Integritet", "copy": "Kopiera", "copied": "Kopierat", "transcript": "Vad videon visar", "video_fallback": "Din webbläsare kan inte spela upp den här videon.", "download": "Ladda ner videon (MP4)", "langue": "Språk"}
TXT["nb"] = {"skip": "Gå til innholdet", "docs": "Dokumentasjon", "pricing": "Priser", "faq": "Vanlige spørsmål", "login": "Logg på", "by": "av S33D", "menu": "Innholdsfortegnelse for dokumentasjonen", "home": "Forside", "prev": "Forrige", "next": "Neste", "updated": "Oppdatert: {d}", "foot_product": "HYPHA, et produkt fra S33D. Driftet tjeneste i Frankrike, på S33Ds egen infrastruktur.", "legal": "Juridisk informasjon", "terms": "Salgsvilkår", "privacy": "Personvern", "copy": "Kopier", "copied": "Kopiert", "transcript": "Hva videoen viser", "video_fallback": "Nettleseren din kan ikke spille av denne videoen.", "download": "Last ned videoen (MP4)", "langue": "Språk"}
TXT["cs"] = {"skip": "Přejít na obsah", "docs": "Dokumentace", "pricing": "Ceník", "faq": "Časté dotazy", "login": "Přihlásit se", "by": "od S33D", "menu": "Obsah dokumentace", "home": "Úvod", "prev": "Předchozí", "next": "Další", "updated": "Aktualizováno: {d}", "foot_product": "HYPHA, produkt společnosti S33D. Hostovaná služba ve Francii, na vlastní infrastruktuře S33D.", "legal": "Právní informace", "terms": "Obchodní podmínky", "privacy": "Ochrana soukromí", "copy": "Kopírovat", "copied": "Zkopírováno", "transcript": "Co video ukazuje", "video_fallback": "Váš prohlížeč toto video nepřehraje.", "download": "Stáhnout video (MP4)", "langue": "Jazyk"}
TXT["hu"] = {"skip": "Ugrás a tartalomhoz", "docs": "Dokumentáció", "pricing": "Árak", "faq": "GYIK", "login": "Bejelentkezés", "by": "az S33D-től", "menu": "A dokumentáció tartalomjegyzéke", "home": "Kezdőlap", "prev": "Előző", "next": "Következő", "updated": "Frissítve: {d}", "foot_product": "A HYPHA az S33D terméke. A szolgáltatás Franciaországban fut, az S33D saját infrastruktúráján.", "legal": "Jogi nyilatkozat", "terms": "Értékesítési feltételek", "privacy": "Adatvédelem", "copy": "Másolás", "copied": "Másolva", "transcript": "Mit mutat a videó", "video_fallback": "A böngésződ nem tudja lejátszani ezt a videót.", "download": "Videó letöltése (MP4)", "langue": "Nyelv"}
TXT["ro"] = {"skip": "Treci la conținut", "docs": "Documentație", "pricing": "Prețuri", "faq": "Întrebări frecvente", "login": "Conectează-te", "by": "de la S33D", "menu": "Cuprinsul documentației", "home": "Acasă", "prev": "Înapoi", "next": "Înainte", "updated": "Actualizat: {d}", "foot_product": "HYPHA, un produs S33D. Serviciu găzduit în Franța, pe infrastructura proprie a S33D.", "legal": "Mențiuni legale", "terms": "Condiții de vânzare", "privacy": "Confidențialitate", "copy": "Copiază", "copied": "Copiat", "transcript": "Ce arată videoclipul", "video_fallback": "Browserul tău nu poate reda acest videoclip.", "download": "Descarcă videoclipul (MP4)", "langue": "Limba"}
TXT["sk"] = {"skip": "Prejsť na obsah", "docs": "Dokumentácia", "pricing": "Cenník", "faq": "Časté otázky", "login": "Prihlásiť sa", "by": "od S33D", "menu": "Obsah dokumentácie", "home": "Úvod", "prev": "Predchádzajúce", "next": "Ďalšie", "updated": "Aktualizované: {d}", "foot_product": "HYPHA, produkt spoločnosti S33D. Hostovaná služba vo Francúzsku, na vlastnej infraštruktúre S33D.", "legal": "Právne informácie", "terms": "Obchodné podmienky", "privacy": "Ochrana súkromia", "copy": "Kopírovať", "copied": "Skopírované", "transcript": "Čo video ukazuje", "video_fallback": "Váš prehliadač toto video neprehrá.", "download": "Stiahnuť video (MP4)", "langue": "Jazyk"}
TXT["hr"] = {"skip": "Preskoči na sadržaj", "docs": "Dokumentacija", "pricing": "Cjenik", "faq": "Česta pitanja", "login": "Prijava", "by": "od S33D", "menu": "Sadržaj dokumentacije", "home": "Početna", "prev": "Prethodno", "next": "Sljedeće", "updated": "Ažurirano: {d}", "foot_product": "HYPHA, proizvod tvrtke S33D. Usluga se nalazi u Francuskoj, na vlastitoj infrastrukturi tvrtke S33D.", "legal": "Pravna napomena", "terms": "Uvjeti prodaje", "privacy": "Privatnost", "copy": "Kopiraj", "copied": "Kopirano", "transcript": "Što prikazuje video", "video_fallback": "Vaš preglednik ne može reproducirati ovaj video.", "download": "Preuzmi video (MP4)", "langue": "Jezik"}
TXT["sl"] = {"skip": "Preskoči na vsebino", "docs": "Dokumentacija", "pricing": "Cenik", "faq": "Pogosta vprašanja", "login": "Prijava", "by": "avtor: S33D", "menu": "Kazalo dokumentacije", "home": "Domov", "prev": "Nazaj", "next": "Naprej", "updated": "Posodobljeno: {d}", "foot_product": "HYPHA, izdelek podjetja S33D. Storitev gostuje v Franciji, na lastni infrastrukturi podjetja S33D.", "legal": "Pravno obvestilo", "terms": "Pogoji prodaje", "privacy": "Zasebnost", "copy": "Kopiraj", "copied": "Kopirano", "transcript": "Kaj prikazuje video", "video_fallback": "Vaš brskalnik ne more predvajati tega videa.", "download": "Prenesi video (MP4)", "langue": "Jezik"}
TXT["tr"] = {"skip": "İçeriğe geç", "docs": "Dokümantasyon", "pricing": "Fiyatlar", "faq": "SSS", "login": "Giriş yapın", "by": "S33D tarafından", "menu": "Dokümantasyon içindekiler", "home": "Ana sayfa", "prev": "Önceki", "next": "Sonraki", "updated": "Güncellendi: {d}", "foot_product": "HYPHA, S33D’nin bir ürünüdür. Fransa’da, S33D’nin kendi altyapısında barındırılan hizmet.", "legal": "Yasal bilgiler", "terms": "Satış koşulları", "privacy": "Gizlilik", "copy": "Kopyala", "copied": "Kopyalandı", "transcript": "Videonun gösterdikleri", "video_fallback": "Tarayıcınız bu videoyu oynatamıyor.", "download": "Videoyu indirin (MP4)", "langue": "Dil"}
TXT["ja"] = {"skip": "コンテンツへスキップ", "docs": "ドキュメント", "pricing": "料金", "faq": "よくある質問", "login": "ログイン", "by": "S33D 提供", "menu": "ドキュメントの目次", "home": "ホーム", "prev": "前へ", "next": "次へ", "updated": "更新日：{d}", "foot_product": "HYPHA は S33D のプロダクトです。サービスはフランス国内の、S33D 自社のインフラでホストされています。", "legal": "法的表示", "terms": "販売条件", "privacy": "プライバシー", "copy": "コピー", "copied": "コピーしました", "transcript": "動画の内容", "video_fallback": "お使いのブラウザーではこの動画を再生できません。", "download": "動画をダウンロード（MP4）", "langue": "言語"}
TXT["ko"] = {"skip": "본문으로 건너뛰기", "docs": "문서", "pricing": "요금", "faq": "자주 묻는 질문", "login": "로그인", "by": "S33D 제공", "menu": "문서 목차", "home": "홈", "prev": "이전", "next": "다음", "updated": "업데이트: {d}", "foot_product": "HYPHA는 S33D의 제품이에요. 서비스는 프랑스에서 S33D의 자체 인프라로 호스팅돼요.", "legal": "법적 고지", "terms": "판매 조건", "privacy": "개인정보 처리", "copy": "복사", "copied": "복사됨", "transcript": "영상 내용", "video_fallback": "브라우저에서 이 영상을 재생할 수 없어요.", "download": "영상 다운로드(MP4)", "langue": "언어"}
TXT["fr"]["langue"], TXT["en"]["langue"] = "Langue", "Language"

SECTIONS = {
    "fr": ["Démarrer", "Installer l'agent", "Intégrations", "Observer", "Alerter et agir", "Administrer"],
    "en": ["Get started", "Install the agent", "Integrations", "Observe", "Alert and act", "Administer"],
}
SECTIONS["es"] = ["Empezar", "Instalar el agente", "Integraciones", "Observar", "Alertar y actuar", "Administrar"]
SECTIONS["de"] = ["Erste Schritte", "Agent installieren", "Integrationen", "Beobachten", "Alarmieren und handeln", "Verwalten"]
SECTIONS["it"] = ["Iniziare", "Installare l’agente", "Integrazioni", "Osservare", "Avvisare e agire", "Amministrare"]
SECTIONS["pt"] = ["Começar", "Instalar o agente", "Integrações", "Observar", "Alertar e agir", "Administrar"]
SECTIONS["pl"] = ["Pierwsze kroki", "Instalacja agenta", "Integracje", "Obserwacja", "Alerty i działania", "Administracja"]
SECTIONS["el"] = ["Ξεκινήστε", "Εγκατάσταση του agent", "Ενσωματώσεις", "Παρατήρηση", "Ειδοποιήσεις και ενέργειες", "Διαχείριση"]
SECTIONS["ar"] = ["البدء", "تثبيت الوكيل", "التكاملات", "المراقبة", "التنبيه والتصرف", "الإدارة"]
SECTIONS["zh"] = ["入门", "安装 Agent", "集成", "观测", "告警与处置", "管理"]
SECTIONS["nl"] = ["Aan de slag", "De agent installeren", "Integraties", "Observeren", "Alarmeren en handelen", "Beheren"]
SECTIONS["sv"] = ["Kom igång", "Installera agenten", "Integrationer", "Observera", "Larma och agera", "Administrera"]
SECTIONS["nb"] = ["Kom i gang", "Installer agenten", "Integrasjoner", "Observer", "Varsle og handle", "Administrer"]
SECTIONS["cs"] = ["Začínáme", "Instalace agenta", "Integrace", "Sledování", "Výstrahy a akce", "Správa"]
SECTIONS["hu"] = ["Első lépések", "Az ügynök telepítése", "Integrációk", "Megfigyelés", "Riasztás és beavatkozás", "Adminisztráció"]
SECTIONS["ro"] = ["Primii pași", "Instalarea agentului", "Integrări", "Observare", "Alertare și acțiune", "Administrare"]
SECTIONS["sk"] = ["Začíname", "Inštalácia agenta", "Integrácie", "Sledovanie", "Výstrahy a akcie", "Správa"]
SECTIONS["hr"] = ["Početak rada", "Instalacija agenta", "Integracije", "Promatranje", "Alarmi i djelovanje", "Administracija"]
SECTIONS["sl"] = ["Začetek", "Namestitev agenta", "Integracije", "Opazovanje", "Alarmi in ukrepanje", "Upravljanje"]
SECTIONS["tr"] = ["Başlarken", "Ajanı kurun", "Entegrasyonlar", "Gözlemleyin", "Uyarı ve müdahale", "Yönetim"]
SECTIONS["ja"] = ["はじめに", "エージェントのインストール", "インテグレーション", "監視", "アラートと対応", "管理"]
SECTIONS["ko"] = ["시작하기", "에이전트 설치", "통합", "관찰", "알림 및 대응", "관리"]

# Vidéos servies sous /media/videos/ ; durée en secondes (ISO 8601 dans les données structurées).
VIDEOS = json.load(open(os.path.join(ICI, "videos", "videos.json"), encoding="utf-8"))


def esc(s):
    return html.escape(str(s), quote=True)


def slugify(s):
    s = s.lower()
    for a, b in (("à", "a"), ("â", "a"), ("ä", "a"), ("é", "e"), ("è", "e"), ("ê", "e"), ("ë", "e"), ("î", "i"), ("ï", "i"),
                 ("ô", "o"), ("ö", "o"), ("ù", "u"), ("û", "u"), ("ü", "u"), ("ç", "c"), ("œ", "oe"), ("’", "-"), ("'", "-")):
        s = s.replace(a, b)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "section"


# ── Markdown réduit ────────────────────────────────────────────────────────────────────────────

def inline(s):
    """Code, liens, gras, italique ; le reste est échappé."""
    out, pos = [], 0
    for m in re.finditer(r"`([^`]+)`", s):
        out.append(_inline_text(s[pos:m.start()]))
        out.append("<code>" + esc(m.group(1)) + "</code>")
        pos = m.end()
    out.append(_inline_text(s[pos:]))
    return "".join(out)


def _inline_text(s):
    s = esc(s).replace("&#x27;", "'")
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: _link(m.group(1), m.group(2)), s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", s)
    return s


def _link(text, url):
    url = html.unescape(url)
    ext = url.startswith("http") and not url.startswith(SITE)
    attrs = ' rel="noopener"' if ext else ""
    return f'<a href="{esc(url)}"{attrs}>{text}</a>'


def markdown(src, ctx):
    lines = src.replace("\r\n", "\n").split("\n")
    out, i, toc = [], 0, []
    para = []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(x.strip() for x in para)) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if not st:
            flush(); i += 1; continue
        if st.startswith("```"):
            flush()
            lang = st[3:].strip()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            cls = f' class="language-{esc(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>" + esc("\n".join(buf)) + "</code></pre>")
            continue
        m = re.match(r"^(#{2,4})\s+(.*)$", st)
        if m:
            flush()
            level, text = len(m.group(1)), m.group(2)
            ident = slugify(text)
            # Page traduite : ancre du titre anglais de même rang (les liens « #… » des traductions la visent) ;
            # elle remplace « section-N » d'un titre non latin et s'ajoute sinon en seconde ancre.
            alias = ctx["alias"].pop(0) if ctx.get("alias") else None
            if alias and ident == "section" and alias not in ctx["ids"]:
                ident, alias = alias, None
            n, base = 2, ident
            while ident in ctx["ids"]:
                ident = f"{base}-{n}"; n += 1
            ctx["ids"].add(ident)
            ctx.setdefault("ordre", []).append(ident)
            second = ""
            if alias and alias != ident and alias not in ctx["ids"]:
                ctx["ids"].add(alias)
                second = f'<span id="{alias}" aria-hidden="true"></span>'
            if level == 2:
                toc.append((ident, text))
            out.append(f'<h{level} id="{ident}">{second}{inline(text)}<a class="anchor" href="#{ident}" aria-hidden="true">#</a></h{level}>')
            i += 1
            continue
        m = re.match(r"^\{\{video:([a-z0-9-]+)\}\}$", st)
        if m:
            flush(); out.append(video_block(m.group(1), ctx)); i += 1; continue
        if st.startswith("<"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip():
                buf.append(lines[i]); i += 1
            out.append("\n".join(buf))
            continue
        if st.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = re.split(r"(?<!\\)\|", lines[i].strip()[1:-1] if lines[i].strip().endswith("|") else lines[i].strip()[1:])
                rows.append([c.strip().replace("\\|", "|") for c in cells]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.match(r"^:?-{2,}:?$", c) for c in r)]
            t = ['<div class="table"><table><thead><tr>'] + [f"<th>{inline(c)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in body:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        if st.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip()); i += 1
            out.append("<blockquote>" + markdown("\n".join(buf), {"ids": ctx["ids"], "lang": ctx["lang"]})[0] + "</blockquote>")
            continue
        if st == "---":
            flush(); out.append("<hr>"); i += 1; continue
        if re.match(r"^([-*]|\d+\.)\s+", st):
            flush()
            html_list, i = parse_list(lines, i)
            out.append(html_list)
            continue
        para.append(line)
        i += 1
    flush()
    return "\n".join(out), toc


def parse_list(lines, i):
    def indent(s):
        return len(s) - len(s.lstrip(" "))
    base = indent(lines[i])
    ordered = bool(re.match(r"^\s*\d+\.\s", lines[i]))
    items = []
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            # Une ligne vide suivie d'un élément du même niveau garde la liste ouverte.
            if i + 1 < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i + 1]) and indent(lines[i + 1]) >= base:
                i += 1; continue
            break
        ind = indent(line)
        m = re.match(r"^\s*([-*]|\d+\.)\s+(.*)$", line)
        if m and ind == base:
            items.append([m.group(2)]); i += 1; continue
        if m and ind > base:
            sub, i = parse_list(lines, i)
            items[-1].append(sub); continue
        if ind > base and items:
            items[-1].append(line.strip()); i += 1; continue
        break
    tag = "ol" if ordered else "ul"
    parts = []
    for it in items:
        text = [x for x in it if not x.startswith("<ul>") and not x.startswith("<ol>")]
        subs = [x for x in it if x.startswith("<ul>") or x.startswith("<ol>")]
        parts.append("<li>" + inline(" ".join(text)) + "".join(subs) + "</li>")
    return f"<{tag}>" + "".join(parts) + f"</{tag}>", i


def video_block(vid, ctx):
    v = VIDEOS[vid]
    lang = ctx["lang"]
    t = TXT[lang]
    vl = lang if lang in v["steps"] else "en"
    base = f"/media/videos/{vid}-{vl}"
    steps = "".join(f"<li>{esc(s)}</li>" for s in v["steps"][vl])
    ctx.setdefault("videos", []).append(vid)
    return (f'<figure class="video" id="video-{vid}"><video controls preload="none" playsinline poster="{base}.jpg" '
            f'width="1280" height="720"><source src="{base}.mp4" type="video/mp4">'
            f'<source src="{base}.webm" type="video/webm">{esc(t["video_fallback"])} '
            f'<a href="{base}.mp4">{esc(t["download"])}</a></video>'
            f'<figcaption><strong>{esc(v["title"][vl])}</strong> · {v["duration"]} s</figcaption>'
            f'<details><summary>{esc(t["transcript"])}</summary><ol>{steps}</ol></details></figure>')


# ── Pages ──────────────────────────────────────────────────────────────────────────────────────

def read_pages():
    pages = []
    for lang in LANGS:
        folder = os.path.join(ICI, "pages", lang)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".md"):
                continue
            raw = open(os.path.join(folder, name), encoding="utf-8").read()
            m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
            if not m:
                raise SystemExit(f"{lang}/{name} : en-tête absent")
            meta = {}
            for line in m.group(1).split("\n"):
                k, _, v = line.partition(":")
                v = v.strip()
                if len(v) >= 2 and v[0] == v[-1] == '"':
                    v = v[1:-1]  # valeur entre guillemets (titre qui porte « : »)
                meta[k.strip()] = v
            for k in ("id", "path", "title", "description"):
                if not meta.get(k):
                    raise SystemExit(f"{lang}/{name} : {k} manquant")
            meta["lang"], meta["body"], meta["file"] = lang, m.group(2), name
            meta["order"] = int(meta.get("order", "999"))
            pages.append(meta)
    return pages


def theme_script():
    return ("<script>try{var t=localStorage.getItem('hypha.theme');if(t==='light'||t==='dark')"
            "document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>")


def page_html(p, pages, by_id):
    lang = p["lang"]
    t = TXT[lang]
    versions = {l: by_id[(p["id"], l)] for l in LANGS if (p["id"], l) in by_id}
    ctx = {"ids": set(), "lang": lang}
    en_page = by_id.get((p["id"], "en"))
    if lang not in ("fr", "en") and en_page:
        ctx_en = {"ids": set(), "lang": "en"}
        markdown(en_page["body"], ctx_en)
        ctx["alias"] = list(ctx_en.get("ordre", []))
    body, toc = markdown(p["body"], ctx)
    kind = p.get("kind", "doc")
    docs = sorted([x for x in pages if x["lang"] == lang and x.get("kind", "doc") == "doc"], key=lambda x: x["order"])
    special = {x["id"]: x for x in pages if x["lang"] == lang}
    url = SITE + p["path"]

    head = [
        "<!doctype html>", f'<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">', "<head>", '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{esc(p['title'])}{'' if p['title'].startswith('HYPHA') else ' · HYPHA'}</title>",
        f'<meta name="description" content="{esc(p["description"])}">',
        f'<link rel="canonical" href="{url}">',
    ]
    if len(versions) > 1:
        head += [f'<link rel="alternate" hreflang="{l}" href="{SITE}{q["path"]}">' for l, q in versions.items()]
        defaut = versions.get("fr") or versions.get("en") or p
        head.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{defaut["path"]}">')
    head += [
        '<meta name="color-scheme" content="dark light">',
        f'<meta property="og:title" content="{esc(p["title"])}">',
        f'<meta property="og:description" content="{esc(p["description"])}">',
        f'<meta property="og:url" content="{url}">', '<meta property="og:type" content="website">',
        f'<meta property="og:locale" content="{LOCALES_OG.get(lang, "en_GB")}">',
        '<meta property="og:site_name" content="HYPHA">',
        '<link rel="icon" type="image/svg+xml" href="/assets/img/hypha.svg">',
        '<link rel="stylesheet" href="/assets/css/site.css">', theme_script(),
        # Décor de Noël de la charte S33D (du 20/11 au 6/01) : guirlande sous la barre, étoile sur le logo.
        '<link rel="stylesheet" href="/assets/noel/noel.css">',
        '<script src="/assets/noel/noel.js" data-noel-auto="0" defer></script>',
        '<script src="/js/consentement-boot.js" defer></script>',
        "<script>addEventListener('DOMContentLoaded',function(){window.S33DNoel&&S33DNoel.poser({barre:'header.top',logo:'.brand-mark',nuit:'.s3-zone-nuit'})})</script>",
    ]
    if ctx.get("videos"):
        head.append(f'<meta property="og:image" content="{SITE}/media/videos/{ctx["videos"][0]}-{lang if lang in ("fr", "en") else "en"}.jpg">')
    for block in structured(p, ctx, special, url):
        head.append('<script type="application/ld+json">' + json.dumps(block, ensure_ascii=False) + "</script>")
    head.append("</head>")

    def nav_link(key, label, extra=""):
        target = special.get(key)
        if not target:
            return ""
        cur = ' aria-current="page"' if (key == p["id"] or (key == "docs" and kind == "doc")) else ""
        return f'<a href="{target["path"]}"{cur}{extra}>{esc(label)}</a>'

    accueils = {x["lang"]: x["path"] for x in pages if x["id"] == "docs"}
    choix = "".join(
        f'<option value="{(versions.get(l) or {}).get("path") or accueils.get(l) or accueils.get("en", "/en/docs/")}" lang="{l}"'
        f'{" selected" if l == lang else ""}>{NOMS[l]}</option>' for l in LANGS if l in accueils or l in versions)
    hide_sm = ' class="hide-sm"'
    top = (f'<a class="skip" href="#contenu">{esc(t["skip"])}</a>'
           f'<header class="top"><div class="top-in"><a class="brand" href="/" aria-label="HYPHA">'
           f'<span class="brand-mark"><img src="/assets/img/hypha.svg" alt="" width="24" height="24"></span>'
           f'<span class="brand-txt"><small>S33D</small><b>HYPHA</b></span></a>'
           f'<nav aria-label="HYPHA">{nav_link("docs", t["docs"])}{nav_link("pricing", t["pricing"])}'
           f'{nav_link("faq", t["faq"], hide_sm)}'
           f'<label class="lang-choix"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="12" cy="12" r="9"/>'
           f'<path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg><span aria-hidden="true">{lang.upper()}</span>'
           f'<select data-langues aria-label="{esc(t["langue"])}">{choix}</select></label>'
           f'<a class="btn" href="/">{esc(t["login"])}</a></nav></div></header>')

    if kind == "doc":
        side = [f'<aside class="side"><details class="nav" open><summary>{esc(t["menu"])}</summary>']
        for sec in SECTIONS[lang]:
            items = [d for d in docs if d.get("section") == sec]
            if not items:
                continue
            side.append(f"<h2>{esc(sec)}</h2><ul>")
            for d in items:
                cur = ' aria-current="page"' if d is p else ""
                side.append(f'<li><a href="{d["path"]}"{cur}>{esc(d.get("nav", d["title"]))}</a></li>')
            side.append("</ul>")
        side.append("</details></aside>")
        idx = docs.index(p)
        prev_p, next_p = (docs[idx - 1] if idx > 0 else None), (docs[idx + 1] if idx + 1 < len(docs) else None)
        pager = '<nav class="pager" aria-label="pages">'
        pager += (f'<a href="{prev_p["path"]}"><small>{esc(t["prev"])}</small>{esc(prev_p.get("nav", prev_p["title"]))}</a>'
                  if prev_p else "<span></span>")
        pager += (f'<a href="{next_p["path"]}" style="text-align:right"><small>{esc(t["next"])}</small>'
                  f'{esc(next_p.get("nav", next_p["title"]))}</a>' if next_p else "<span></span>")
        pager += "</nav>"
        crumbs = "" if p["id"] == "docs" else (f'<div class="crumbs"><a href="{special["docs"]["path"]}">{esc(t["docs"])}</a> › '
                                                f'{esc(p.get("section", ""))}</div>')
        wrap_cls, side_html = "wrap", "".join(side)
    else:
        wrap_cls, side_html, pager, crumbs = "wrap single", "", "", ""

    updated = f'<p class="updated">{esc(t["updated"].format(d=fmt_date(p.get("updated"), lang)))}</p>' if p.get("updated") else ""
    lead = f'<p class="lead">{inline(p["lead"])}</p>' if p.get("lead") else ""
    main = (f'<div class="{wrap_cls}">{side_html}<main class="doc" id="contenu">{crumbs}<h1>{esc(p["title"])}</h1>{lead}'
            f"{body}{updated}{pager}</main></div>")
    foot = (f'<footer class="foot"><div class="foot-in"><span class="grow">© 2026 S33D · {esc(t["foot_product"])}</span>'
            + "".join(nav_link(k, lab) for k, lab in (("docs", t["docs"]), ("pricing", t["pricing"]), ("faq", t["faq"]),
                                                       ("legal", t["legal"]), ("terms", t["terms"]), ("privacy", t["privacy"])))
            + f'<a href="#" data-s33d-cookies hidden>{esc(COOKIES.get(lang, "Cookies"))}</a>'
            + '<a href="https://s33d.fr" rel="noopener">s33d.fr</a></div></footer>')
    script = ("<script>(function(){var c=" + json.dumps(t["copy"]) + ",d=" + json.dumps(t["copied"]) + ";"
              "document.querySelectorAll('.doc pre').forEach(function(p){var b=document.createElement('button');"
              "b.type='button';b.className='copy';b.textContent=c;b.onclick=function(){var x=p.querySelector('code');"
              "navigator.clipboard&&navigator.clipboard.writeText(x?x.innerText:p.innerText).then(function(){b.textContent=d;"
              "setTimeout(function(){b.textContent=c},1500)})};p.appendChild(b)});"
              "var n=document.querySelector('.side details');if(n&&window.matchMedia('(max-width: 860px)').matches)n.removeAttribute('open');"
              "document.querySelectorAll('select[data-langues]').forEach(function(s){s.addEventListener('change',function(){"
              "var o=s.options[s.selectedIndex],l=o.getAttribute('lang');try{localStorage.setItem('hypha.lang',l)}catch(e){}"
              "var h=location.hostname.split('.');document.cookie='s3_langue='+l+'; path=/; max-age=31536000; SameSite=Lax; Secure'"
              "+(h.length>1?'; domain=.'+h.slice(-2).join('.'):'');location.href=s.value})});"
              "})();</script>")
    return "\n".join(head) + f"\n<body>\n{top}\n{main}\n{foot}\n{script}\n</body>\n</html>\n"


def fmt_date(iso, lang):
    if not iso:
        return ""
    y, m, d = (int(x) for x in iso.split("-"))
    mois = MOIS.get(lang)
    if lang == "zh":
        return f"{y}年{m}月{d}日"
    if not mois:
        return date(y, m, d).strftime("%d %B %Y").lstrip("0")
    return FORMATS_DATE.get(lang, "{d} {m} {y}").format(d=d, m=mois[m - 1], y=y)


# Mois dans une date (génitif en polonais, grec, tchèque, slovaque et croate ; numéro seul en japonais) et ordre
# jour / mois / année par langue (année d'abord en hongrois, japonais et coréen).
MOIS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    "pt": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"],
    "pl": ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"],
    "el": ["Ιανουαρίου", "Φεβρουαρίου", "Μαρτίου", "Απριλίου", "Μαΐου", "Ιουνίου", "Ιουλίου", "Αυγούστου", "Σεπτεμβρίου", "Οκτωβρίου", "Νοεμβρίου", "Δεκεμβρίου"],
    "ar": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
    "nl": ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"],
    "sv": ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december"],
    "nb": ["januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "desember"],
    "cs": ["ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září", "října", "listopadu", "prosince"],
    "hu": ["január", "február", "március", "április", "május", "június", "július", "augusztus", "szeptember", "október", "november", "december"],
    "ro": ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"],
    "sk": ["januára", "februára", "marca", "apríla", "mája", "júna", "júla", "augusta", "septembra", "októbra", "novembra", "decembra"],
    "hr": ["siječnja", "veljače", "ožujka", "travnja", "svibnja", "lipnja", "srpnja", "kolovoza", "rujna", "listopada", "studenoga", "prosinca"],
    "sl": ["januar", "februar", "marec", "april", "maj", "junij", "julij", "avgust", "september", "oktober", "november", "december"],
    "tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"],
    "ja": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"],
    "ko": ["1월", "2월", "3월", "4월", "5월", "6월", "7월", "8월", "9월", "10월", "11월", "12월"],
}
FORMATS_DATE = {"es": "{d} de {m} de {y}", "pt": "{d} de {m} de {y}", "de": "{d}. {m} {y}",
                "nb": "{d}. {m} {y}", "cs": "{d}. {m} {y}", "hu": "{y}. {m} {d}.", "sk": "{d}. {m} {y}", "hr": "{d}. {m} {y}.", "sl": "{d}. {m} {y}", "ja": "{y}年{m}月{d}日", "ko": "{y}년 {m} {d}일"}


def structured(p, ctx, special, url):
    """Données structurées schema.org : fil d'Ariane, FAQ, vidéos, logiciel (tarifs)."""
    lang = p["lang"]
    out = []
    if p.get("kind", "doc") == "doc" and p["id"] != "docs" and "docs" in special:
        out.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": TXT[lang]["docs"], "item": SITE + special["docs"]["path"]},
            {"@type": "ListItem", "position": 2, "name": p["title"], "item": url}]})
    if p["id"] == "faq":
        qa = re.findall(r"^###\s+(.+?)\n(.*?)(?=^###\s|^##\s|\Z)", p["body"], re.M | re.S)
        out.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q.strip(),
             "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\s+", " ", re.sub(r"[`*]|\[([^\]]+)\]\([^)]+\)", r"\1", a)).strip()}}
            for q, a in qa]})
    for vid in ctx.get("videos", []):
        v = VIDEOS[vid]
        vl = lang if lang in v["title"] else "en"   # vidéos tournées en français et en anglais seulement
        out.append({"@context": "https://schema.org", "@type": "VideoObject", "name": v["title"][vl],
                    "description": " ".join(v["steps"][vl]), "thumbnailUrl": f"{SITE}/media/videos/{vid}-{vl}.jpg",
                    "contentUrl": f"{SITE}/media/videos/{vid}-{vl}.mp4", "uploadDate": v["date"],
                    "duration": f"PT{v['duration']}S", "inLanguage": vl})
    if p["id"] == "pricing":
        out.append({"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "HYPHA",
                    "applicationCategory": "BusinessApplication", "operatingSystem": "Linux, Windows",
                    "url": SITE, "publisher": {"@type": "Organization", "name": "S33D", "url": "https://s33d.fr"},
                    "offers": [
                        {"@type": "Offer", "name": "Libre", "price": "0", "priceCurrency": "EUR"},
                        {"@type": "Offer", "name": "Découverte", "price": "0", "priceCurrency": "EUR"},
                        {"@type": "Offer", "name": "Pro", "priceCurrency": "EUR", "priceSpecification": {
                            "@type": "UnitPriceSpecification", "price": "2.00", "priceCurrency": "EUR", "valueAddedTaxIncluded": False,
                            "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitText": "host / month"}}}]})
    return out


def write(path, content):
    full = os.path.join(UI, path.lstrip("/"))
    if full.endswith("/"):
        full += "index.html"
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    return full


def main():
    pages = read_pages()
    by_id = {(p["id"], p["lang"]): p for p in pages}
    paths = set()
    for p in pages:
        if p["path"] in paths:
            raise SystemExit(f"chemin en double : {p['path']}")
        paths.add(p["path"])
        if not p["path"].endswith("/"):
            raise SystemExit(f"{p['path']} : un chemin de page finit par /")
    for p in pages:
        write(p["path"], page_html(p, pages, by_id))
    # Plan du site : chaque page avec sa version dans l'autre langue. Les entrées de l'accueil
    # (ui/index.html, ui/en/index.html, ui/es/index.html…, écrites à la main) viennent en tête.
    entrees = [("fr", "/")] + [(lg, f"/{lg}/") for lg in LANGS[1:]]
    accueil = "".join(f'<xhtml:link rel="alternate" hreflang="{lg}" href="{SITE}{u}"/>'
                      for lg, u in entrees + [("x-default", "/")])
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    sm += [f"<url><loc>{SITE}{u}</loc>{accueil}</url>" for _, u in entrees]
    for p in sorted(pages, key=lambda x: x["path"]):
        sm.append(f"<url><loc>{SITE}{p['path']}</loc>")
        if p.get("updated"):
            sm.append(f"<lastmod>{p['updated']}</lastmod>")
        for lang in LANGS:
            q = by_id.get((p["id"], lang))
            if q:
                sm.append(f'<xhtml:link rel="alternate" hreflang="{lang}" href="{SITE}{q["path"]}"/>')
        sm.append("</url>")
    sm.append("</urlset>")
    write("/sitemap.xml", "\n".join(sm) + "\n")
    write("/robots.txt", "User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /v1/\nDisallow: /install/\nDisallow: /share/\n"
                         f"\nSitemap: {SITE}/sitemap.xml\n")
    print(f"{len(pages)} pages écrites dans {UI}")


if __name__ == "__main__":
    sys.exit(main())
