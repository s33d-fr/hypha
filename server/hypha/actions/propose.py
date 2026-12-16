"""Gestes nommés d'une action à distance et gestes reconnus dans la partie « Correctif » d'une
explication (contrat § 28). Sans accès à la base.

Aucune commande libre ne sort d'ici : seulement un geste (`restart_service`…) et ses paramètres,
validés par des expressions fermées. L'agent revérifie tout contre sa propre conf.
"""
import fnmatch
import re
import unicodedata

KINDS = ("restart_service", "start_service", "stop_service", "reset_failed", "run_script", "update_agent")
SERVICE_KINDS = ("restart_service", "start_service", "stop_service", "reset_failed")
# Gestes jamais proposés depuis une réponse de l'IA (ni retenus par service.proposals, ni acceptés
# par POST /actions avec origin.explain) : l'arrêt d'un service se propose à la main.
AI_REFUSED_KINDS = ("stop_service",)
VERB_KIND = {"restart": "restart_service", "start": "start_service", "stop": "stop_service"}
UNIT_RE = re.compile(r"^[A-Za-z0-9@._:\\-]{1,200}$")
WIN_SERVICE_RE = re.compile(r"^[A-Za-z0-9_.\-$ ]{1,200}$")
SCRIPT_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,100}$")
VERSION_RE = re.compile(r"^\d{1,4}\.\d{1,4}\.\d{1,6}(-[0-9A-Za-z.\-]{1,40})?$")

FIX_TITLES = {"correctif", "correctifs", "fix", "fixes", "correction", "corrections", "remediation",
              "solution", "solucion", "korrektur", "behebung", "correzione"}
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", re.M)
_SYSTEMCTL_RE = re.compile(r"(?:^|[\s`;|&(>$])(?:sudo\s+)?systemctl\s+(?:--?[\w-]+\s+)*(restart|start|stop)\s+([^\n;|&`)]+)")
_SERVICE_RE = re.compile(r"(?:^|[\s`;|&(>$])(?:sudo\s+)?service\s+([A-Za-z0-9@._\-]+)\s+(restart|start|stop)\b")
_PS_RE = re.compile(r"\b(Restart|Start|Stop)-Service\s+(?:-Name\s+)?(?:\"([^\"]+)\"|'([^']+)'|([A-Za-z0-9_.\-$]+))",
                    re.I)

LABELS = {
    "fr": {"reset_failed": "Oublier l’échec de {name} sur {host}",
           "restart_service": "Redémarrer {name} sur {host}", "start_service": "Démarrer {name} sur {host}",
           "stop_service": "Arrêter {name} sur {host}", "reason": "Correctif proposé par l'IA : {command}"},
    "en": {"reset_failed": "Clear the failed state of {name} on {host}",
           "restart_service": "Restart {name} on {host}", "start_service": "Start {name} on {host}",
           "stop_service": "Stop {name} on {host}", "reason": "Fix suggested by the AI: {command}"},
    "es": {"reset_failed": "Borrar el estado de fallo de {name} en {host}",
           "restart_service": "Reiniciar {name} en {host}", "start_service": "Iniciar {name} en {host}",
           "stop_service": "Detener {name} en {host}", "reason": "Corrección propuesta por la IA: {command}"},
    "de": {"reset_failed": "Fehlerstatus von {name} auf {host} zurücksetzen",
           "restart_service": "{name} auf {host} neu starten", "start_service": "{name} auf {host} starten",
           "stop_service": "{name} auf {host} stoppen", "reason": "Von der KI vorgeschlagene Korrektur: {command}"},
    "it": {"reset_failed": "Azzera lo stato di errore di {name} su {host}",
           "restart_service": "Riavvia {name} su {host}", "start_service": "Avvia {name} su {host}",
           "stop_service": "Arresta {name} su {host}", "reason": "Correzione proposta dall’IA: {command}"},
    "pt": {"reset_failed": "Limpar o estado de falha de {name} em {host}",
           "restart_service": "Reiniciar {name} em {host}", "start_service": "Iniciar {name} em {host}",
           "stop_service": "Parar {name} em {host}", "reason": "Correção proposta pela IA: {command}"},
    "pl": {"reset_failed": "Wyczyść stan błędu {name} na {host}",
           "restart_service": "Uruchom ponownie {name} na {host}", "start_service": "Uruchom {name} na {host}",
           "stop_service": "Zatrzymaj {name} na {host}", "reason": "Poprawka zaproponowana przez AI: {command}"},
    "el": {"reset_failed": "Καθαρισμός κατάστασης αποτυχίας του {name} στο {host}",
           "restart_service": "Επανεκκίνηση {name} στο {host}", "start_service": "Εκκίνηση {name} στο {host}",
           "stop_service": "Διακοπή {name} στο {host}", "reason": "Διόρθωση που προτείνει η ΤΝ: {command}"},
    "ar": {"reset_failed": "مسح حالة الفشل لـ {name} على {host}",
           "restart_service": "إعادة تشغيل {name} على {host}", "start_service": "تشغيل {name} على {host}",
           "stop_service": "إيقاف {name} على {host}", "reason": "إصلاح يقترحه الذكاء الاصطناعي: {command}"},
    "zh": {"reset_failed": "清除 {host} 上 {name} 的失败状态",
           "restart_service": "在 {host} 上重启 {name}", "start_service": "在 {host} 上启动 {name}",
           "stop_service": "在 {host} 上停止 {name}", "reason": "AI 建议的修复：{command}"},
    "nl": {"reset_failed": "Foutstatus van {name} op {host} wissen",
           "restart_service": "{name} herstarten op {host}", "start_service": "{name} starten op {host}", "stop_service": "{name} stoppen op {host}", "reason": "Door de AI voorgestelde oplossing: {command}"},
    "sv": {"reset_failed": "Rensa felstatus för {name} på {host}",
           "restart_service": "Starta om {name} på {host}", "start_service": "Starta {name} på {host}", "stop_service": "Stoppa {name} på {host}", "reason": "Åtgärd föreslagen av AI: {command}"},
    "nb": {"reset_failed": "Fjern feilstatus for {name} på {host}",
           "restart_service": "Start {name} på nytt på {host}", "start_service": "Start {name} på {host}", "stop_service": "Stopp {name} på {host}", "reason": "Utbedring foreslått av KI: {command}"},
    "cs": {"reset_failed": "Vymazat stav selhání {name} na {host}",
           "restart_service": "Restartovat {name} na {host}", "start_service": "Spustit {name} na {host}", "stop_service": "Zastavit {name} na {host}", "reason": "Opravu navrhla AI: {command}"},
    "hu": {"reset_failed": "{name} hibaállapotának törlése ezen: {host}",
           "restart_service": "{name} újraindítása ezen: {host}", "start_service": "{name} elindítása ezen: {host}", "stop_service": "{name} leállítása ezen: {host}", "reason": "A mesterséges intelligencia javasolt javítása: {command}"},
    "ro": {"reset_failed": "Șterge starea de eșec a {name} pe {host}",
           "restart_service": "Repornește {name} pe {host}", "start_service": "Pornește {name} pe {host}", "stop_service": "Oprește {name} pe {host}", "reason": "Remediere propusă de IA: {command}"},
    "sk": {"reset_failed": "Vymazať stav zlyhania {name} na {host}",
           "restart_service": "Reštartovať {name} na {host}", "start_service": "Spustiť {name} na {host}", "stop_service": "Zastaviť {name} na {host}", "reason": "Opravu navrhla AI: {command}"},
    "hr": {"reset_failed": "Obriši stanje pogreške za {name} na {host}",
           "restart_service": "Ponovno pokreni {name} na {host}", "start_service": "Pokreni {name} na {host}", "stop_service": "Zaustavi {name} na {host}", "reason": "Ispravak koji predlaže umjetna inteligencija: {command}"},
    "sl": {"reset_failed": "Počisti stanje napake za {name} na {host}",
           "restart_service": "Znova zaženi {name} na {host}", "start_service": "Zaženi {name} na {host}", "stop_service": "Ustavi {name} na {host}", "reason": "Popravek, ki ga predlaga umetna inteligenca: {command}"},
    "tr": {"reset_failed": "{host} üzerinde {name} hata durumunu temizle",
           "restart_service": "{host} üzerinde {name} hizmetini yeniden başlat", "start_service": "{host} üzerinde {name} hizmetini başlat", "stop_service": "{host} üzerinde {name} hizmetini durdur", "reason": "Yapay zekânın önerdiği düzeltme: {command}"},
    "ja": {"reset_failed": "{host} の {name} の失敗状態を消去",
           "restart_service": "{host} の {name} を再起動", "start_service": "{host} の {name} を起動", "stop_service": "{host} の {name} を停止", "reason": "AI が提案する修正：{command}"},
    "ko": {"reset_failed": "{host}에서 {name}의 실패 상태 지우기",
           "restart_service": "{host}에서 {name} 다시 시작", "start_service": "{host}에서 {name} 시작", "stop_service": "{host}에서 {name} 중지", "reason": "AI가 제안한 해결 방법: {command}"},
}


def _fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c)).strip(" :*_`")


# Titres de la partie « Correctif » dans les autres langues de l'interface (comparés repliés).
FIX_TITLES |= {_fold(x) for x in (
    "corrección", "solución", "soluzione", "lösung", "correção", "correções", "solução",
    "poprawka", "naprawa", "rozwiązanie", "διόρθωση", "επιδιόρθωση", "λύση",
    "الإصلاح", "الحل", "العلاج", "修复", "修复方法", "修复措施", "解决方案",
    "Oplossing",
    "Åtgärd",
    "Utbedring",
    "Oprava",
    "Javítás",
    "Remediere",
    "Oprava",
    "Ispravak",
    "Popravek",
    "Düzeltme",
    "修正方法",
    "해결 방법")}


def fix_section(markdown: str) -> str:
    """Texte de la partie « Correctif » (« Fix »…) ; à défaut, la 3e partie d'une réponse en quatre."""
    heads = list(_HEADING_RE.finditer(markdown or ""))
    parts = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(markdown)
        parts.append((_fold(h.group(1)), markdown[h.end():end]))
    for title, body in parts:
        if title in FIX_TITLES or title.split(" ")[0] in FIX_TITLES:
            return body
    return parts[2][1] if len(parts) >= 4 else ""


UNIT_SUFFIXES = (".service", ".socket", ".timer", ".target", ".mount", ".automount", ".path", ".slice", ".scope",
                 ".swap", ".device")
# Unités qui regroupent d'autres unités ou changent l'état de la machine (`poweroff.target`,
# `system.slice`…) : aucun geste de service ne les touche, quelle que soit la conf de l'agent.
REFUSED_UNIT_SUFFIXES = (".target", ".slice", ".scope", ".swap", ".device")
# Services qui éteignent, redémarrent ou basculent la machine en mode de secours : refusés même si la
# conf du client remplace le motif par défaut `systemd-*` de deny_services.
REFUSED_UNITS = frozenset({"systemd-poweroff.service", "systemd-reboot.service", "systemd-halt.service",
                           "systemd-kexec.service", "systemd-soft-reboot.service", "rescue.service",
                           "emergency.service"})


def unit_name(name: str) -> str | None:
    """Nom d'unité systemd ; sans suffixe connu, `.service` (`php-fpm8.3` → `php-fpm8.3.service`).
    None : nom invalide, type d'unité refusé (REFUSED_UNIT_SUFFIXES) ou unité refusée (REFUSED_UNITS)."""
    name = name.strip().strip("'\"")
    if not UNIT_RE.match(name) or name.startswith("-") or name.endswith(REFUSED_UNIT_SUFFIXES):
        return None
    unit = name if name.endswith(UNIT_SUFFIXES) else name + ".service"
    return None if unit in REFUSED_UNITS else unit


def find_gestures(text: str) -> list[dict]:
    """Gestes de service reconnus : [{kind, os, params, command}], dans l'ordre, sans doublon."""
    found: list[tuple[int, dict]] = []
    for m in _SYSTEMCTL_RE.finditer(text or ""):
        for token in m.group(2).split():
            if token.startswith("-"):
                continue
            unit = unit_name(token)
            if unit is None:
                break
            found.append((m.start(), {"kind": VERB_KIND[m.group(1)], "os": "linux", "params": {"unit": unit},
                                      "command": " ".join(m.group(0).split())}))
    for m in _SERVICE_RE.finditer(text or ""):
        unit = unit_name(m.group(1))
        if unit:
            found.append((m.start(), {"kind": VERB_KIND[m.group(2)], "os": "linux", "params": {"unit": unit},
                                      "command": " ".join(m.group(0).split())}))
    for m in _PS_RE.finditer(text or ""):
        name = (m.group(2) or m.group(3) or m.group(4) or "").strip()
        if WIN_SERVICE_RE.match(name):
            found.append((m.start(), {"kind": VERB_KIND[m.group(1).lower()], "os": "windows",
                                      "params": {"service": name}, "command": " ".join(m.group(0).split())}))
    out, seen = [], set()
    for _, g in sorted(found, key=lambda x: x[0]):
        key = (g["kind"], tuple(sorted(g["params"].items())))
        if key not in seen:
            seen.add(key)
            out.append(g)
    return out


def label(kind: str, params: dict, hostname: str, lang: str) -> str:
    lab = LABELS.get(lang, LABELS["en"])
    name = params.get("unit") or params.get("service") or params.get("script") or params.get("version") or ""
    return lab.get(kind, kind).format(name=name, host=hostname)


def reason(command: str, lang: str) -> str:
    return LABELS.get(lang, LABELS["en"])["reason"].format(command=command)[:500]


def validate_params(kind: str, params, os_name: str | None) -> dict:
    """Paramètres d'un geste, vérifiés ; ValueError sinon. Linux : `unit`, Windows : `service`."""
    if kind not in KINDS:
        raise ValueError(f"kind attendu : {'|'.join(KINDS)}")
    if not isinstance(params, dict):
        raise ValueError("params doit être un objet")
    windows = (os_name or "").lower() == "windows"
    if kind == "reset_failed" and windows:
        raise ValueError("reset_failed : unités systemd seulement")
    if kind in SERVICE_KINDS:
        if set(params) - {"unit", "service"} or len(params) != 1:
            raise ValueError("params : {\"unit\": …} (Linux) ou {\"service\": …} (Windows)")
        value = params.get("unit") or params.get("service")
        if not isinstance(value, str):
            raise ValueError("nom de service attendu")
        if windows:
            if not WIN_SERVICE_RE.match(value.strip()):
                raise ValueError("nom de service Windows invalide")
            return {"service": value.strip()}
        unit = unit_name(value)
        if unit is None:
            raise ValueError("nom d'unité systemd invalide, ou unité refusée (.target, .slice, .scope, .swap, "
                             ".device, arrêt, redémarrage, secours)")
        return {"unit": unit}
    if kind == "run_script":
        if set(params) != {"script"} or not isinstance(params["script"], str) or not SCRIPT_RE.match(params["script"]):
            raise ValueError("params : {\"script\": nom déclaré dans la conf de l'agent}")
        return {"script": params["script"]}
    if set(params) != {"version"} or not isinstance(params["version"], str) or not VERSION_RE.match(params["version"]):
        raise ValueError("params : {\"version\": \"0.4.0\"}")
    return {"version": params["version"]}


def capable(capabilities: dict | None, kind: str, params: dict) -> tuple[bool, str]:
    """L'agent annonce-t-il ce geste (`agents.capabilities.actions`) ?"""
    act = (capabilities or {}).get("actions") or {}
    if not act.get("enabled"):
        return False, "les actions à distance sont coupées dans la conf de l'agent (actions.enabled)"
    if kind not in (act.get("kinds") or []):
        return False, f"l'agent n'autorise pas le geste {kind} (actions.allow)"
    if kind == "run_script" and params.get("script") not in (act.get("scripts") or []):
        return False, f"script inconnu de l'agent : {params.get('script')}"
    # Agents 0.13.2 et suivants : motifs actions.services / deny_services annoncés. Même règle que
    # l'agent (suffixe .service facultatif sous Linux, casse ignorée sous Windows) : aucun bouton
    # ne propose un geste que l'agent refusera. Agent plus ancien : pas de motifs, pas de filtre.
    if kind in SERVICE_KINDS and isinstance(act.get("services"), list):
        windows = "service" in params
        name = str((params.get("service") if windows else params.get("unit")) or "")
        if not windows and "." not in name:
            name += ".service"
        if _service_match(act.get("deny_services") or [], name, windows):
            return False, f"{name} interdit par actions.deny_services de l'agent"
        if not _service_match(act["services"], name, windows):
            return False, f"{name} hors de actions.services de l'agent"
    return True, ""


def _service_match(patterns: list, name: str, fold: bool) -> bool:
    short = name[:-len(".service")] if name.endswith(".service") else name
    for p in patterns:
        if not isinstance(p, str):
            continue
        pp, n, s = (p.lower(), name.lower(), short.lower()) if fold else (p, name, short)
        if fnmatch.fnmatchcase(n, pp) or fnmatch.fnmatchcase(s, pp):
            return True
    return False
