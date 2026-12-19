"""Envoi des notifications sans bloquer la boucle du worker (contrat §§ 7, 18).

Canaux : courriel (SMTP, HTML + texte), webhook, Slack, Teams, Telegram, Discord, Google Chat,
Mattermost (format Slack), ntfy, PagerDuty (Events API v2 : trigger/resolve), Opsgenie
(create/close par alias), outils de tickets (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine : file du worker, tickets/) et notifications push (Web Push vers les appareils des destinataires,
hypha/push). Délai de 10 s par appel, deux reprises espacées (le push reprend lui-même appareil par
appareil : un échec n'y est jamais renvoyé aux appareils déjà servis).

Les envois du worker passent par une file traitée en tâche de fond. Une notification perdue (file
pleine, worker arrêté) est journalisée ; l'état du moniteur, lui, est déjà en base avec son
événement. L'API (essai d'un canal, incidents, rapports) envoie directement par `deliver_all`.
"""
import asyncio
import html
import logging
import smtplib
import ssl
from dataclasses import dataclass, field
from email.message import EmailMessage
from urllib.parse import quote

import httpx

from ..config import Settings
from ..push import service as push
from ..synthetics.netguard import ALLOW_PRIVATE, TargetRefused, check_url, guarded_transport

log = logging.getLogger("hypha.notify")

STATE_COLORS = {"OK": "2EB67D", "WARN": "ECB22E", "ALERT": "E01E5A", "NODATA": "888888"}
# Libellés des notifications dans la langue du canal (config.lang ; français par défaut).
TEXTES = {'fr': {'state': {'OK': 'rétabli', 'WARN': 'avertissement', 'ALERT': 'alerte', 'NODATA': 'sans données'}, 'prio': {1: 'P1 critique', 2: 'P2 haute', 3: 'P3 moyenne', 4: 'P4 basse', 5: 'P5 info'}, 'prefix': {'renotify': '[relance] ', 'escalation': '[escalade] ', 'flapping': '[instable] ', 'reminder': '[toujours] ', 'test': '[essai] '}, 'etat': 'État', 'priorite': 'Priorité', 'groupe': 'Groupe', 'valeur': 'Valeur', 'seuil': 'Seuil', 'explication': 'Explication', 'erreurs': "Dernières erreurs de l'hôte", 'ouvrir': 'Ouvrir dans HYPHA', 'expliquer': "Expliquer avec l'IA", 'pied': 'HYPHA, supervision S33D'}, 'en': {'state': {'OK': 'recovered', 'WARN': 'warning', 'ALERT': 'alert', 'NODATA': 'no data'}, 'prio': {1: 'P1 critical', 2: 'P2 high', 3: 'P3 medium', 4: 'P4 low', 5: 'P5 info'}, 'prefix': {'renotify': '[reminder] ', 'escalation': '[escalation] ', 'flapping': '[flapping] ', 'reminder': '[still] ', 'test': '[test] '}, 'etat': 'State', 'priorite': 'Priority', 'groupe': 'Group', 'valeur': 'Value', 'seuil': 'Threshold', 'explication': 'Explanation', 'erreurs': 'Latest errors on the host', 'ouvrir': 'Open in HYPHA', 'expliquer': 'Explain with AI', 'pied': 'HYPHA, monitoring by S33D'}, 'es': {'state': {'OK': 'restablecido', 'WARN': 'aviso', 'ALERT': 'alerta', 'NODATA': 'sin datos'}, 'prio': {1: 'P1 crítica', 2: 'P2 alta', 3: 'P3 media', 4: 'P4 baja', 5: 'P5 info'}, 'prefix': {'renotify': '[recordatorio] ', 'escalation': '[escalado] ', 'flapping': '[inestable] ', 'reminder': '[sigue] ', 'test': '[prueba] '}, 'etat': 'Estado', 'priorite': 'Prioridad', 'groupe': 'Grupo', 'valeur': 'Valor', 'seuil': 'Umbral', 'explication': 'Explicación', 'erreurs': 'Últimos errores del host', 'ouvrir': 'Abrir en HYPHA', 'expliquer': 'Explicar con la IA', 'pied': 'HYPHA, la supervisión de S33D'}, 'de': {'state': {'OK': 'behoben', 'WARN': 'Warnung', 'ALERT': 'Alarm', 'NODATA': 'keine Daten'}, 'prio': {1: 'P1 kritisch', 2: 'P2 hoch', 3: 'P3 mittel', 4: 'P4 niedrig', 5: 'P5 Info'}, 'prefix': {'renotify': '[Erinnerung] ', 'escalation': '[Eskalation] ', 'flapping': '[instabil] ', 'reminder': '[weiterhin] ', 'test': '[Test] '}, 'etat': 'Status', 'priorite': 'Priorität', 'groupe': 'Gruppe', 'valeur': 'Wert', 'seuil': 'Schwellenwert', 'explication': 'Erklärung', 'erreurs': 'Letzte Fehler des Hosts', 'ouvrir': 'In HYPHA öffnen', 'expliquer': 'Mit KI erklären', 'pied': 'HYPHA, Monitoring von S33D'}, 'it': {'state': {'OK': 'ripristinato', 'WARN': 'avviso', 'ALERT': 'allarme', 'NODATA': 'nessun dato'}, 'prio': {1: 'P1 critica', 2: 'P2 alta', 3: 'P3 media', 4: 'P4 bassa', 5: 'P5 info'}, 'prefix': {'renotify': '[promemoria] ', 'escalation': '[escalation] ', 'flapping': '[instabile] ', 'reminder': '[ancora] ', 'test': '[prova] '}, 'etat': 'Stato', 'priorite': 'Priorità', 'groupe': 'Gruppo', 'valeur': 'Valore', 'seuil': 'Soglia', 'explication': 'Spiegazione', 'erreurs': 'Ultimi errori dell’host', 'ouvrir': 'Apri in HYPHA', 'expliquer': 'Spiega con l’IA', 'pied': 'HYPHA, il monitoraggio di S33D'}, 'pt': {'state': {'OK': 'reposto', 'WARN': 'aviso', 'ALERT': 'alerta', 'NODATA': 'sem dados'}, 'prio': {1: 'P1 crítica', 2: 'P2 alta', 3: 'P3 média', 4: 'P4 baixa', 5: 'P5 info'}, 'prefix': {'renotify': '[lembrete] ', 'escalation': '[escalamento] ', 'flapping': '[instável] ', 'reminder': '[ainda] ', 'test': '[teste] '}, 'etat': 'Estado', 'priorite': 'Prioridade', 'groupe': 'Grupo', 'valeur': 'Valor', 'seuil': 'Limiar', 'explication': 'Explicação', 'erreurs': 'Últimos erros do anfitrião', 'ouvrir': 'Abrir no HYPHA', 'expliquer': 'Explicar com a IA', 'pied': 'HYPHA, a supervisão da S33D'}, 'pl': {'state': {'OK': 'przywrócono', 'WARN': 'ostrzeżenie', 'ALERT': 'alert', 'NODATA': 'brak danych'}, 'prio': {1: 'P1 krytyczny', 2: 'P2 wysoki', 3: 'P3 średni', 4: 'P4 niski', 5: 'P5 info'}, 'prefix': {'renotify': '[przypomnienie] ', 'escalation': '[eskalacja] ', 'flapping': '[niestabilny] ', 'reminder': '[nadal] ', 'test': '[test] '}, 'etat': 'Stan', 'priorite': 'Priorytet', 'groupe': 'Grupa', 'valeur': 'Wartość', 'seuil': 'Próg', 'explication': 'Wyjaśnienie', 'erreurs': 'Ostatnie błędy hosta', 'ouvrir': 'Otwórz w HYPHA', 'expliquer': 'Wyjaśnij z AI', 'pied': 'HYPHA, monitoring od S33D'}, 'el': {'state': {'OK': 'αποκαταστάθηκε', 'WARN': 'προειδοποίηση', 'ALERT': 'ειδοποίηση', 'NODATA': 'χωρίς δεδομένα'}, 'prio': {1: 'P1 κρίσιμη', 2: 'P2 υψηλή', 3: 'P3 μέτρια', 4: 'P4 χαμηλή', 5: 'P5 πληροφορία'}, 'prefix': {'renotify': '[υπενθύμιση] ', 'escalation': '[κλιμάκωση] ', 'flapping': '[ασταθές] ', 'reminder': '[ακόμη] ', 'test': '[δοκιμή] '}, 'etat': 'Κατάσταση', 'priorite': 'Προτεραιότητα', 'groupe': 'Ομάδα', 'valeur': 'Τιμή', 'seuil': 'Όριο', 'explication': 'Εξήγηση', 'erreurs': 'Τελευταία σφάλματα του host', 'ouvrir': 'Άνοιγμα στο HYPHA', 'expliquer': 'Εξήγηση με ΤΝ', 'pied': 'HYPHA, η παρακολούθηση της S33D'}, 'ar': {'state': {'OK': 'تمت الاستعادة', 'WARN': 'تحذير', 'ALERT': 'تنبيه', 'NODATA': 'لا توجد بيانات'}, 'prio': {1: 'P1 حرجة', 2: 'P2 عالية', 3: 'P3 متوسطة', 4: 'P4 منخفضة', 5: 'P5 معلومات'}, 'prefix': {'renotify': '[تذكير] ', 'escalation': '[تصعيد] ', 'flapping': '[غير مستقر] ', 'reminder': '[مستمر] ', 'test': '[اختبار] '}, 'etat': 'الحالة', 'priorite': 'الأولوية', 'groupe': 'المجموعة', 'valeur': 'القيمة', 'seuil': 'العتبة', 'explication': 'الشرح', 'erreurs': 'آخر أخطاء المضيف', 'ouvrir': 'فتح في HYPHA', 'expliquer': 'الشرح بالذكاء الاصطناعي', 'pied': 'HYPHA، المراقبة من S33D'}, 'zh': {'state': {'OK': '已恢复', 'WARN': '警告', 'ALERT': '告警', 'NODATA': '无数据'}, 'prio': {1: 'P1 紧急', 2: 'P2 高', 3: 'P3 中', 4: 'P4 低', 5: 'P5 信息'}, 'prefix': {'renotify': '[再次提醒] ', 'escalation': '[升级] ', 'flapping': '[抖动] ', 'reminder': '[仍在] ', 'test': '[测试] '}, 'etat': '状态', 'priorite': '优先级', 'groupe': '分组', 'valeur': '数值', 'seuil': '阈值', 'explication': '原因说明', 'erreurs': '主机最近的错误', 'ouvrir': '在 HYPHA 中打开', 'expliquer': '用 AI 解释', 'pied': 'HYPHA，S33D 的监控平台'}, 'nl': {'state': {'OK': 'hersteld', 'WARN': 'waarschuwing', 'ALERT': 'alarm', 'NODATA': 'geen gegevens'}, 'prio': {1: 'P1 kritiek', 2: 'P2 hoog', 3: 'P3 gemiddeld', 4: 'P4 laag', 5: 'P5 info'}, 'prefix': {'renotify': '[herinnering] ', 'escalation': '[escalatie] ', 'flapping': '[instabiel] ', 'reminder': '[nog steeds] ', 'test': '[test] '}, 'etat': 'Status', 'priorite': 'Prioriteit', 'groupe': 'Groep', 'valeur': 'Waarde', 'seuil': 'Drempel', 'explication': 'Uitleg', 'erreurs': 'Laatste fouten van de host', 'ouvrir': 'Openen in HYPHA', 'expliquer': 'Uitleg door AI', 'pied': 'HYPHA, monitoring door S33D'}, 'sv': {'state': {'OK': 'återställd', 'WARN': 'varning', 'ALERT': 'larm', 'NODATA': 'inga data'}, 'prio': {1: 'P1 kritisk', 2: 'P2 hög', 3: 'P3 medel', 4: 'P4 låg', 5: 'P5 info'}, 'prefix': {'renotify': '[påminnelse] ', 'escalation': '[eskalering] ', 'flapping': '[instabil] ', 'reminder': '[fortfarande] ', 'test': '[test] '}, 'etat': 'Tillstånd', 'priorite': 'Prioritet', 'groupe': 'Grupp', 'valeur': 'Värde', 'seuil': 'Tröskel', 'explication': 'Förklaring', 'erreurs': 'Värdens senaste fel', 'ouvrir': 'Öppna i HYPHA', 'expliquer': 'Förklara med AI', 'pied': 'HYPHA, övervakning från S33D'}, 'nb': {'state': {'OK': 'gjenopprettet', 'WARN': 'advarsel', 'ALERT': 'alarm', 'NODATA': 'ingen data'}, 'prio': {1: 'P1 kritisk', 2: 'P2 høy', 3: 'P3 middels', 4: 'P4 lav', 5: 'P5 info'}, 'prefix': {'renotify': '[påminnelse] ', 'escalation': '[eskalering] ', 'flapping': '[ustabil] ', 'reminder': '[fortsatt] ', 'test': '[test] '}, 'etat': 'Tilstand', 'priorite': 'Prioritet', 'groupe': 'Gruppe', 'valeur': 'Verdi', 'seuil': 'Terskel', 'explication': 'Forklaring', 'erreurs': 'Vertens siste feil', 'ouvrir': 'Åpne i HYPHA', 'expliquer': 'Forklar med KI', 'pied': 'HYPHA, overvåking fra S33D'}, 'cs': {'state': {'OK': 'obnoveno', 'WARN': 'upozornění', 'ALERT': 'výstraha', 'NODATA': 'bez dat'}, 'prio': {1: 'P1 kritická', 2: 'P2 vysoká', 3: 'P3 střední', 4: 'P4 nízká', 5: 'P5 info'}, 'prefix': {'renotify': '[připomenutí] ', 'escalation': '[eskalace] ', 'flapping': '[nestabilní] ', 'reminder': '[stále trvá] ', 'test': '[zkouška] '}, 'etat': 'Stav', 'priorite': 'Priorita', 'groupe': 'Skupina', 'valeur': 'Hodnota', 'seuil': 'Práh', 'explication': 'Vysvětlení', 'erreurs': 'Poslední chyby hostitele', 'ouvrir': 'Otevřít v HYPHA', 'expliquer': 'Vysvětlit pomocí AI', 'pied': 'HYPHA, monitoring od S33D'}, 'hu': {'state': {'OK': 'helyreállt', 'WARN': 'figyelmeztetés', 'ALERT': 'riasztás', 'NODATA': 'nincs adat'}, 'prio': {1: 'P1 kritikus', 2: 'P2 magas', 3: 'P3 közepes', 4: 'P4 alacsony', 5: 'P5 info'}, 'prefix': {'renotify': '[ismételt értesítés] ', 'escalation': '[eszkaláció] ', 'flapping': '[ingadozó] ', 'reminder': '[még mindig] ', 'test': '[próba] '}, 'etat': 'Állapot', 'priorite': 'Prioritás', 'groupe': 'Csoport', 'valeur': 'Érték', 'seuil': 'Küszöb', 'explication': 'Magyarázat', 'erreurs': 'A gazdagép legutóbbi hibái', 'ouvrir': 'Megnyitás a HYPHA-ban', 'expliquer': 'Magyarázd el mesterséges intelligenciával', 'pied': 'HYPHA, S33D-felügyelet'}, 'ro': {'state': {'OK': 'restabilit', 'WARN': 'avertisment', 'ALERT': 'alertă', 'NODATA': 'fără date'}, 'prio': {1: 'P1 critică', 2: 'P2 ridicată', 3: 'P3 medie', 4: 'P4 scăzută', 5: 'P5 info'}, 'prefix': {'renotify': '[renotificare] ', 'escalation': '[escaladare] ', 'flapping': '[instabil] ', 'reminder': '[încă activ] ', 'test': '[test] '}, 'etat': 'Stare', 'priorite': 'Prioritate', 'groupe': 'Grup', 'valeur': 'Valoare', 'seuil': 'Prag', 'explication': 'Explicație', 'erreurs': 'Ultimele erori ale gazdei', 'ouvrir': 'Deschide în HYPHA', 'expliquer': 'Explică cu IA', 'pied': 'HYPHA, monitorizare S33D'}, 'sk': {'state': {'OK': 'obnovené', 'WARN': 'upozornenie', 'ALERT': 'výstraha', 'NODATA': 'bez údajov'}, 'prio': {1: 'P1 kritická', 2: 'P2 vysoká', 3: 'P3 stredná', 4: 'P4 nízka', 5: 'P5 info'}, 'prefix': {'renotify': '[pripomenutie] ', 'escalation': '[eskalácia] ', 'flapping': '[nestabilné] ', 'reminder': '[stále trvá] ', 'test': '[skúška] '}, 'etat': 'Stav', 'priorite': 'Priorita', 'groupe': 'Skupina', 'valeur': 'Hodnota', 'seuil': 'Prah', 'explication': 'Vysvetlenie', 'erreurs': 'Posledné chyby hostiteľa', 'ouvrir': 'Otvoriť v HYPHA', 'expliquer': 'Vysvetliť pomocou AI', 'pied': 'HYPHA, monitoring od S33D'}, 'hr': {'state': {'OK': 'ponovno uspostavljeno', 'WARN': 'upozorenje', 'ALERT': 'alarm', 'NODATA': 'nema podataka'}, 'prio': {1: 'P1 kritičan', 2: 'P2 visok', 3: 'P3 srednji', 4: 'P4 nizak', 5: 'P5 info'}, 'prefix': {'renotify': '[ponovljena obavijest] ', 'escalation': '[eskalacija] ', 'flapping': '[nestabilno] ', 'reminder': '[još uvijek] ', 'test': '[probno] '}, 'etat': 'Stanje', 'priorite': 'Prioritet', 'groupe': 'Grupa', 'valeur': 'Vrijednost', 'seuil': 'Prag', 'explication': 'Objašnjenje', 'erreurs': 'Zadnje pogreške hosta', 'ouvrir': 'Otvori u HYPHA', 'expliquer': 'Objasni umjetnom inteligencijom', 'pied': 'HYPHA, nadzor S33D'}, 'sl': {'state': {'OK': 'ponovno vzpostavljeno', 'WARN': 'opozorilo', 'ALERT': 'alarm', 'NODATA': 'ni podatkov'}, 'prio': {1: 'P1 kritična', 2: 'P2 visoka', 3: 'P3 srednja', 4: 'P4 nizka', 5: 'P5 info'}, 'prefix': {'renotify': '[ponovno obvestilo] ', 'escalation': '[stopnjevanje] ', 'flapping': '[nestabilno] ', 'reminder': '[še vedno] ', 'test': '[preizkus] '}, 'etat': 'Stanje', 'priorite': 'Prioriteta', 'groupe': 'Skupina', 'valeur': 'Vrednost', 'seuil': 'Prag', 'explication': 'Razlaga', 'erreurs': 'Zadnje napake gostitelja', 'ouvrir': 'Odpri v HYPHA', 'expliquer': 'Razloži z umetno inteligenco', 'pied': 'HYPHA, nadzor S33D'}, 'tr': {'state': {'OK': 'düzeldi', 'WARN': 'uyarı', 'ALERT': 'alarm', 'NODATA': 'veri yok'}, 'prio': {1: 'P1 kritik', 2: 'P2 yüksek', 3: 'P3 orta', 4: 'P4 düşük', 5: 'P5 bilgi'}, 'prefix': {'renotify': '[hatırlatma] ', 'escalation': '[yükseltme] ', 'flapping': '[kararsız] ', 'reminder': '[hâlâ sürüyor] ', 'test': '[deneme] '}, 'etat': 'Durum', 'priorite': 'Öncelik', 'groupe': 'Grup', 'valeur': 'Değer', 'seuil': 'Eşik', 'explication': 'Açıklama', 'erreurs': 'Ana makinenin son hataları', 'ouvrir': 'HYPHA’da aç', 'expliquer': 'Yapay zekâ ile açıkla', 'pied': 'HYPHA, S33D izleme çözümü'}, 'ja': {'state': {'OK': '復旧', 'WARN': '警告', 'ALERT': 'アラート', 'NODATA': 'データなし'}, 'prio': {1: 'P1 緊急', 2: 'P2 高', 3: 'P3 中', 4: 'P4 低', 5: 'P5 情報'}, 'prefix': {'renotify': '[再通知] ', 'escalation': '[エスカレーション] ', 'flapping': '[不安定] ', 'reminder': '[継続中] ', 'test': '[テスト] '}, 'etat': '状態', 'priorite': '優先度', 'groupe': 'グループ', 'valeur': '値', 'seuil': 'しきい値', 'explication': '説明', 'erreurs': 'ホストの直近のエラー', 'ouvrir': 'HYPHA で開く', 'expliquer': 'AI で説明', 'pied': 'HYPHA、S33D の監視'}, 'ko': {'state': {'OK': '복구됨', 'WARN': '경고', 'ALERT': '경보', 'NODATA': '데이터 없음'}, 'prio': {1: 'P1 긴급', 2: 'P2 높음', 3: 'P3 보통', 4: 'P4 낮음', 5: 'P5 정보'}, 'prefix': {'renotify': '[재알림] ', 'escalation': '[에스컬레이션] ', 'flapping': '[불안정] ', 'reminder': '[계속 발생] ', 'test': '[테스트] '}, 'etat': '상태', 'priorite': '우선순위', 'groupe': '그룹', 'valeur': '값', 'seuil': '임계값', 'explication': '설명', 'erreurs': '호스트의 최근 오류', 'ouvrir': 'HYPHA에서 열기', 'expliquer': 'AI로 설명', 'pied': 'HYPHA, S33D 모니터링'}}
STATE_LABELS = TEXTES["fr"]["state"]
PRIORITY_LABELS = TEXTES["fr"]["prio"]
TIMEOUT_S = 10
ATTEMPTS = ((1, 2), (2, 10), (3, 0))          # essai, pause avant le suivant
PAGERDUTY_URL = "https://events.pagerduty.com/v2/enqueue"
OPSGENIE_URLS = {"eu": "https://api.eu.opsgenie.com", "us": "https://api.opsgenie.com"}
PREFIX = TEXTES["fr"]["prefix"]


@dataclass
class Notice:
    channel: dict             # ligne notification_channels
    monitor: dict             # {id, name, type, priority?}
    group: str
    state: str
    previous: str | None
    value: float | None
    message: str
    url: str
    renotify: bool = False
    allow_private: bool = False
    kind: str = "alert"       # alert | renotify | escalation | flapping | reminder | test | incident | report
    subject_override: str | None = None
    threshold: float | None = None
    explain_url: str | None = None
    logs: list = field(default_factory=list)      # 5 dernières lignes d'erreur de l'hôte (courriel)
    html_body: str | None = None                   # rapport : HTML déjà rendu
    dedup_key: str | None = None
    extra: dict | None = None                      # outils de tickets : fenêtre d'une maintenance (start, end en ms)

    @property
    def lang(self) -> str:
        lg = ((self.channel or {}).get("config") or {}).get("lang")
        return lg if lg in TEXTES else "fr"

    @property
    def T(self) -> dict:
        return TEXTES[self.lang]

    @property
    def subject(self) -> str:
        if self.subject_override:
            return self.subject_override
        pf = self.T["prefix"]
        prefix = pf["renotify"] if self.renotify and self.kind == "alert" else pf.get(self.kind, "")
        group = "" if self.group == "*" else f" ({self.group})"
        prio = self.monitor.get("priority")
        p = f"[P{prio}] " if prio else ""
        return f"{prefix}[HYPHA] [{self.state}] {p}{self.monitor['name']}{group}"

    @property
    def key(self) -> str:
        return self.dedup_key or f"{self.monitor.get('id')}:{self.group}"

    def webhook_payload(self) -> dict:
        return {"monitor": self.monitor, "group": self.group, "state": self.state, "value": self.value,
                "message": self.message, "url": self.url, "kind": self.kind,
                "priority": self.monitor.get("priority"), "previous": self.previous}


class Notifier:
    def __init__(self, settings: Settings, max_queue: int = 2000, concurrency: int = 5, db=None):
        self.settings = settings
        self.db = db                  # base du worker : destinataires des canaux push
        self.queue: asyncio.Queue[Notice] = asyncio.Queue(maxsize=max_queue)
        self.sem = asyncio.Semaphore(concurrency)
        self.client: httpx.AsyncClient | None = None
        self._tasks: set[asyncio.Task] = set()

    def submit(self, notice: Notice) -> None:
        try:
            self.queue.put_nowait(notice)
        except asyncio.QueueFull:
            log.error("file de notifications pleine : %s perdue", notice.subject)

    async def run(self) -> None:
        self.client = make_client()
        try:
            while True:
                notice = await self.queue.get()
                task = asyncio.create_task(self._deliver(notice))
                self._tasks.add(task)
                task.add_done_callback(self._tasks.discard)
        finally:
            for t in list(self._tasks):
                t.cancel()
            await self.client.aclose()

    async def _deliver(self, n: Notice) -> None:
        async with self.sem:
            await deliver(self.settings, self.client, n, self.db)


def make_client() -> httpx.AsyncClient:
    """Client partagé entre organisations : connexions gardées (garde posée par `send` pour chaque envoi)
    et jamais réutilisées, pour qu'une connexion ouverte sous une garde ne serve pas sous une autre."""
    transport = guarded_transport(None, limits=httpx.Limits(max_keepalive_connections=0))
    return httpx.AsyncClient(timeout=TIMEOUT_S, follow_redirects=False, headers={"User-Agent": "HYPHA-Notifier/0.4"},
                             transport=transport)


async def deliver(settings: Settings, client: httpx.AsyncClient, n: Notice, db=None) -> tuple[bool, str]:
    """Trois essais au plus ; rend (réussi, détail)."""
    last = ""
    for attempt, pause in ATTEMPTS:
        try:
            detail = await send(settings, client, n, db)
            return True, detail or "envoyé"
        except TargetRefused as e:
            log.error("canal %s refusé : %s", n.channel["id"], e)
            return False, f"adresse refusée : {e}"
        except push.PushRefused as e:
            log.error("canal push %s : %s (%s)", n.channel["id"], e, n.subject)
            return False, str(e)
        except Exception as e:
            last = str(e) or type(e).__name__
            log.warning("envoi %s vers le canal %s (essai %s) en échec : %s",
                        n.channel["kind"], n.channel["id"], attempt, last)
            if pause:
                await asyncio.sleep(pause)
    log.error("notification abandonnée après 3 essais : %s", n.subject)
    return False, last


async def deliver_all(settings: Settings, notices: list[Notice]) -> list[tuple[bool, str]]:
    """Envoi direct (hors worker), canal par canal ; une erreur n'empêche pas les suivants."""
    if not notices:
        return []
    async with make_client() as client:
        return list(await asyncio.gather(*(deliver(settings, client, n) for n in notices)))


MONITOR_KINDS = ("alert", "renotify", "escalation", "flapping", "reminder")


def text_body(n: Notice) -> str:
    T = n.T
    sep = " : " if n.lang == "fr" else ": "
    lines = [n.message, ""]
    if n.kind in MONITOR_KINDS:
        lines += [f"{T['etat']}{sep}{n.state} ({T['state'].get(n.state, n.state)})"]
        if n.group != "*":
            lines.append(f"{T['groupe']}{sep}{n.group}")
        if n.value is not None:
            lines.append(f"{T['valeur']}{sep}{n.value}")
        if n.threshold is not None:
            lines.append(f"{T['seuil']}{sep}{n.threshold}")
    lines += ["", n.url]
    if n.explain_url:
        lines.append(f"{T['explication']}{sep}{n.explain_url}")
    if n.logs:
        lines += ["", f"{T['erreurs']}{sep.rstrip()}"] + [f"  {line}" for line in n.logs]
    return "\n".join(lines) + "\n"


def alert_html(n: Notice) -> str:
    """Courriel HTML sobre : bandeau coloré par état, valeur, seuil, liens, dernières erreurs."""
    e = html.escape
    # Libellés fixes, en contenu d'élément : apostrophes laissées telles quelles (même octet qu'avant les langues).
    lab = lambda v: html.escape(v, quote=False)  # noqa: E731
    T = n.T
    rtl = n.lang == "ar"
    color = STATE_COLORS.get(n.state, "888888")
    rows = []
    if n.kind in MONITOR_KINDS:
        rows.append((T["etat"], f"{n.state} ({T['state'].get(n.state, n.state)})"))
        if n.monitor.get("priority"):
            rows.append((T["priorite"], T["prio"].get(n.monitor["priority"], str(n.monitor["priority"]))))
    if n.group != "*":
        rows.append((T["groupe"], n.group))
    if n.value is not None:
        rows.append((T["valeur"], f"{n.value:.4g}" if isinstance(n.value, float) else str(n.value)))
    if n.threshold is not None:
        rows.append((T["seuil"], f"{n.threshold:g}"))
    table = "".join(f'<tr><td style="padding:{"4px 0 4px 12px" if rtl else "4px 12px 4px 0"};color:#666">{e(k)}</td>'
                    f'<td style="padding:4px 0"><strong>{e(str(v))}</strong></td></tr>' for k, v in rows)
    links = f'<a href="{e(n.url)}" style="color:#1d4ed8">{lab(T["ouvrir"])}</a>'
    if n.explain_url:
        links += f' · <a href="{e(n.explain_url)}" style="color:#1d4ed8">{lab(T["expliquer"])}</a>'
    logs = ""
    if n.logs:
        logs = (f'<p style="margin:16px 0 4px;color:#666">{lab(T["erreurs"])}</p>'
                '<pre style="background:#f4f4f5;padding:8px;font-size:12px;white-space:pre-wrap;margin:0">'
                + e("\n".join(n.logs)) + "</pre>")
    message = e(n.message).replace("\n", "<br>")
    return (f'<!doctype html><html lang="{n.lang}" dir="{"rtl" if rtl else "ltr"}"><body style="margin:0;padding:16px;background:#ffffff">'
            f'<div style="font-family:system-ui,-apple-system,Segoe UI,Arial,sans-serif;max-width:640px;color:#18181b">'
            f'<div style="border-{"right" if rtl else "left"}:6px solid #{color};background:#fafafa;padding:10px 14px;font-size:16px">'
            f'<strong>{e(n.subject)}</strong></div>'
            f'<p style="margin:16px 0">{message}</p>'
            f'<table style="border-collapse:collapse;font-size:14px">{table}</table>'
            f'<p style="margin:16px 0">{links}</p>{logs}'
            f'<p style="margin:24px 0 0;color:#999;font-size:12px">{lab(T["pied"])}</p>'
            f'</div></body></html>')


def _pd_severity(state: str) -> str:
    return {"ALERT": "critical", "WARN": "warning", "NODATA": "warning"}.get(state, "info")


def pagerduty_event(n: Notice, routing_key: str, action: str | None = None) -> dict:
    action = action or ("resolve" if n.state == "OK" else "trigger")
    body = {"routing_key": routing_key, "event_action": action, "dedup_key": n.key[:255]}
    if action == "trigger":
        host = next((p.partition(":")[2] for p in n.group.split(",") if p.startswith("host:")), None)
        body["payload"] = {"summary": f"{n.subject} — {n.message}"[:1024], "source": host or "hypha",
                           "severity": "info" if n.kind == "test" else _pd_severity(n.state),
                           "component": n.monitor.get("name"), "group": n.group, "class": n.monitor.get("type"),
                           "custom_details": {"value": n.value, "state": n.state, "message": n.message}}
        body["links"] = [{"href": n.url, "text": "HYPHA"}]
        body["client"], body["client_url"] = "HYPHA", n.url
    return body


def opsgenie_create(n: Notice) -> dict:
    prio = n.monitor.get("priority")
    return {"message": n.subject[:130], "alias": n.key[:512], "description": text_body(n)[:15000],
            "priority": f"P{prio}" if prio in (1, 2, 3, 4, 5) else ("P5" if n.kind == "test" else "P3"),
            "source": "HYPHA", "tags": ["hypha", str(n.monitor.get("type") or "monitor")],
            "details": {"group": n.group, "state": n.state, "url": n.url}}


def telegram_text(n: Notice) -> str:
    return f"{n.subject}\n{n.message}\n{n.url}"[:4000]


def discord_payload(n: Notice) -> dict:
    return {"embeds": [{"title": n.subject[:256], "description": n.message[:4000], "url": n.url,
                        "color": int(STATE_COLORS.get(n.state, "888888"), 16)}]}


def ntfy_payload(n: Notice, topic: str) -> dict:
    return {"topic": topic, "title": n.subject[:250], "message": n.message[:4000] or n.subject, "click": n.url,
            "priority": {"ALERT": 5, "WARN": 4, "NODATA": 3}.get(n.state, 3),
            "tags": [{"ALERT": "rotating_light", "WARN": "warning", "OK": "white_check_mark"}.get(n.state, "bell")]}


async def _post(client, url, payload=None, headers=None, allow_private=False):
    await check_url(url, allow_private)
    r = await client.post(url, json=payload, headers=headers or {})
    if not 200 <= r.status_code < 300:
        raise RuntimeError(f"réponse {r.status_code}")
    return r


def _runtime_db():
    from ..runtime import rt
    return rt().db


async def send(settings: Settings, client: httpx.AsyncClient, n: Notice, db=None) -> str | None:
    """Un envoi ; rend un détail facultatif (push : appareils servis). `db` : base du worker, sinon celle
    du processus API. La garde réseau du client vaut celle de l'organisation pendant tout l'envoi."""
    token = ALLOW_PRIVATE.set(bool(n.allow_private))
    try:
        return await _send(settings, client, n, db)
    finally:
        ALLOW_PRIVATE.reset(token)


async def _send(settings: Settings, client: httpx.AsyncClient, n: Notice, db=None) -> str | None:
    kind, cfg = n.channel["kind"], n.channel.get("config") or {}
    if kind == "push":
        return await push.send_notice(settings, client, n, db or _runtime_db())
    if kind == "email":
        await asyncio.to_thread(send_email, settings, cfg.get("to") or [], n)
        return
    if kind == "telegram":
        url = f"https://api.telegram.org/bot{cfg.get('bot_token', '')}/sendMessage"
        r = await client.post(url, json={"chat_id": cfg.get("chat_id"), "text": telegram_text(n),
                                          "disable_web_page_preview": True})
        if r.status_code != 200:
            raise RuntimeError(f"réponse {r.status_code} de Telegram")
        return
    if kind == "pagerduty":
        if n.kind == "test":
            await _post(client, PAGERDUTY_URL, pagerduty_event(n, cfg.get("routing_key", ""), "trigger"))
            await _post(client, PAGERDUTY_URL, pagerduty_event(n, cfg.get("routing_key", ""), "resolve"))
            return
        await _post(client, PAGERDUTY_URL, pagerduty_event(n, cfg.get("routing_key", "")))
        return
    if kind in ("glpi", "servicenow", "jira", "itop", "znuny", "redmine"):
        # Outils de tickets (§§ 57, 58) : le worker passe par leur file ; ici, l'essai du canal seul ouvre un vrai ticket.
        from ..tickets import service as tickets
        if n.kind == "test":
            return await tickets.test(client, n)
        return "non transmis : un outil de tickets reçoit les problèmes, les incidents et les maintenances par sa file"
    if kind == "opsgenie":
        base = OPSGENIE_URLS.get(cfg.get("region", "eu"), OPSGENIE_URLS["eu"])
        headers = {"Authorization": f"GenieKey {cfg.get('api_key', '')}"}
        close = f"{base}/v2/alerts/{quote(n.key[:512], safe='')}/close?identifierType=alias"
        if n.state != "OK" or n.kind == "test":
            await _post(client, f"{base}/v2/alerts", opsgenie_create(n), headers)
        if n.state == "OK" or n.kind == "test":
            await _post(client, close, {"source": "HYPHA", "note": n.message[:1000]}, headers)
        return
    url = cfg.get("url", "")
    if kind == "ntfy":
        headers = {"Authorization": f"Bearer {cfg['token']}"} if cfg.get("token") else {}
        await _post(client, url.rstrip("/"), ntfy_payload(n, cfg.get("topic", "")), headers, n.allow_private)
        return
    if kind == "webhook":
        payload = n.webhook_payload()
        headers = {k: v for k, v in (cfg.get("headers") or {}).items() if isinstance(v, str)}
    elif kind in ("slack", "mattermost"):
        payload = {"text": f"*{n.subject}*\n{n.message}\n<{n.url}|Ouvrir dans HYPHA>"}
        headers = {}
    elif kind == "googlechat":
        payload = {"text": f"*{n.subject}*\n{n.message}\n{n.url}"}
        headers = {}
    elif kind == "discord":
        payload = discord_payload(n)
        headers = {}
    else:
        payload = teams_card(n)
        headers = {}
    await _post(client, url, payload, headers, n.allow_private)


def send_email(settings: Settings, to: list[str], n: Notice) -> None:
    s = settings
    if not s.smtp_host or not to:
        raise RuntimeError("SMTP non configuré (HYPHA_SMTP_HOST) ou destinataire absent")
    msg = EmailMessage()
    msg["Subject"] = n.subject
    msg["From"] = s.smtp_from or s.smtp_user
    msg["To"] = ", ".join(to)
    msg.set_content(text_body(n))
    msg.add_alternative(n.html_body or alert_html(n), subtype="html")
    ctx = ssl.create_default_context()
    if s.smtp_security == "ssl":
        server = smtplib.SMTP_SSL(s.smtp_host, s.smtp_port, timeout=20, context=ctx)
    else:
        server = smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=20)
    with server:
        if s.smtp_security == "starttls":
            server.starttls(context=ctx)
        if s.smtp_user:
            server.login(s.smtp_user, s.smtp_password)
        server.send_message(msg)


def teams_card(n: Notice) -> dict:
    """Carte adaptative : format accepté par les webhooks entrants Teams (flux Workflows)."""
    return {
        "type": "message",
        "attachments": [{
            "contentType": "application/vnd.microsoft.card.adaptive",
            "content": {
                "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                "type": "AdaptiveCard", "version": "1.4",
                "body": [
                    {"type": "TextBlock", "size": "Medium", "weight": "Bolder", "text": n.subject, "wrap": True,
                     "color": {"ALERT": "Attention", "WARN": "Warning", "OK": "Good"}.get(n.state, "Default")},
                    {"type": "TextBlock", "text": n.message, "wrap": True},
                ],
                "actions": [{"type": "Action.OpenUrl", "title": "Ouvrir dans HYPHA", "url": n.url}],
            },
        }],
    }
