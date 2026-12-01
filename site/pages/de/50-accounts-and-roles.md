---
id: accounts
path: /de/docs/accounts-and-roles/
title: Konten, Rollen, Schlüssel und Audit-Log
nav: Konten und Rollen
section: Verwalten
order: 50
updated: 2026-11-19
description: Die Mitglieder eines HYPHA-Workspace, ihre Rollen, Ingestion- und Anwendungsschlüssel sowie das Audit-Log verwalten.
lead: Vier Rollen, zwei Arten von Schlüsseln und ein Protokoll jeder Änderung.
---
## Workspaces und Anmeldung

- Auf hypha.s33d.fr melden Sie sich mit einem S33D-Konto an (Single Sign-On). Ein Konto kann mehreren Workspaces angehören; die Auswahl oben auf dem Bildschirm wechselt zwischen ihnen.
- Beim Selbst-Hosting sind Konten lokal (Login und Passwort), und eine Anmeldung über OpenID Connect kann ergänzt werden.
- Eine Sitzung dauert 7 Tage.

## Rollen

| Rolle | Darf |
|---|---|
| Nur lesen (`viewer`) | alles sehen, eine Erklärung anfordern |
| Mitglied (`member`) | zusätzlich: Monitore, Dashboards, Wartungsfenster, Incidents, Ansichten, Synthetic-Tests, SLOs, Berichte, eine Aktion vorschlagen |
| Administrator (`admin`) | zusätzlich: Kanäle, Schlüssel, Mitglieder, Log-Maskierung, Flotte, Freigabe von Aktionen, Statusseiten, öffentliche Freigabe von Dashboards |
| Eigentümer (`owner`) | alles; nur ein Eigentümer kann einen weiteren Eigentümer ernennen |

## Einladen

**Einstellungen › Mitglieder**: eine E-Mail-Adresse und eine Rolle. Die Einladung wird wirksam, wenn sich die Person mit dieser Adresse anmeldet. Ein Administrator kann jederzeit eine Rolle ändern oder ein Mitglied entfernen.

## Schlüssel

**Einstellungen › API-Schlüssel**:

| Schlüssel | Dient zum | Header |
|---|---|---|
| Ingestion | Senden von Daten: Agents, OpenTelemetry | `X-Hypha-Api-Key` (oder `Authorization: Bearer` für OTLP) |
| Anwendung | Aufrufen der API der Oberfläche aus einem Skript | `X-Hypha-App-Key` |

- Ein Schlüssel beginnt mit `hph_`, gefolgt von 40 Zeichen. Er wird nur einmal angezeigt, beim Anlegen: HYPHA behält nur seinen Fingerabdruck.
- Ein Anwendungsschlüssel handelt mit der Rolle der Person, die ihn angelegt hat.
- Ein Ingestion-Schlüssel öffnet die API der Oberfläche nicht.
- Ein Schlüssel wird mit einem Klick widerrufen; Agents, die ihn verwenden, werden sofort abgewiesen. Um ihn zu ersetzen, legen Sie den neuen an, installieren Sie ihn (`HYPHA_FORCE_CONF=1` bei der Neuinstallation) und widerrufen Sie dann den alten.

## Audit-Log

**Einstellungen › Audit** (Administrator): Jeder Schreibvorgang über die Oberfläche oder die API wird aufgenommen: Anlegen, Ändern, Löschen, Quittieren, Wartungsfenster, Freigabe oder Ablehnung einer Aktion, Testversand, Schlüsselrotation, Anmeldung, Abmeldung. Jeweils mit: Datum, Urheber, Objekt, Zusammenfassung, Zustand davor und danach, IP-Adresse. Filter nach Zeitraum, Urheber, Objekttyp, Aktion und Text.

Einträge werden 13 Monate lang aufbewahrt.

## Verbrauch

**Einstellungen › Verbrauch** zeigt Tag für Tag die empfangenen Logzeilen und ihr Volumen, Metrikpunkte, Spans, RUM-Ereignisse und Prüfungen sowie die Anzahl der Hosts, Geräte und Serien und die gesprächigsten Services. Siehe auch [Tarife und Abrechnung](/de/docs/plans-and-billing/).

## Profil

**Einstellungen › Profil**: Ihr Konto, Ihr Workspace, sein Hosting sowie Ihre Präferenzen für Sprache (Französisch oder Englisch) und Theme (dunkel oder hell), im Browser gespeichert.
