---
id: alerts
path: /en/docs/alerts-and-channels/
title: Alerts, Problems view and notification channels
nav: Alerts and channels
section: Alert and act
order: 41
updated: 2026-12-19
description: The HYPHA Problems view, acknowledgement, priorities, escalations, the notification channels (email, push notifications, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) and the ticketing tools: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine.
lead: A single list of what is wrong, sorted by priority, and notifications that reach the place where the team works.
---
## The Problems view

At the top of the sidebar, **Problems** lists every monitor group of the workspace that is not OK, sorted by priority then age. A count of unacknowledged problems stays visible in the sidebar.

For each line: priority, state, monitor, group, host, value, running duration, acknowledgement, last notification. Actions:

- **Acknowledge**, with a comment: renotifications and escalations stop; a return to OK clears the acknowledgement. Multiple selection acknowledges in bulk.
- **Explain**: S33D's AI describes the probable cause (see [Explain and repair](/en/docs/explain-and-repair/)).
- **Put in downtime** (see [Downtimes](/en/docs/downtimes/)).
- **Open an incident**, pre-filled with the monitor, the group and their history (see [Incidents](/en/docs/incidents/)).

Filters: priority, state, acknowledged or not, held by a downtime or a dependency, free text.

## Priorities

| Priority | Colour | Suggested use |
|---|---|---|
| P1 | red | service down for customers |
| P2 | orange | outage getting worse or hitting a feature |
| P3 | yellow | degradation to handle within the day |
| P4 | blue | to schedule |
| P5 | grey | information |

## Notification channels

**Settings › Notification channels** (administrator role). Each channel has a **Send a test** button.

| Channel | Settings |
|---|---|
| Email | one or more addresses; plain HTML message with the state, value, threshold, link to the monitor and to the explanation, and the host's latest log lines |
| Push notifications | all members of the workspace or selected members; notification on the phones and computers they enabled, with the link to the problem and its explanation, and an **Acknowledge** button (see [Mobile app](/en/docs/mobile-app/)) |
| Webhook | address and headers; JSON body `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | incoming webhook address |
| Telegram | bot token and chat identifier |
| ntfy | server, topic, optional token |
| PagerDuty | routing key (Events API v2): trigger then resolve |
| Opsgenie | API key and region (EU or US): create then close |
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | ticketing tools, connected in Settings › Ticketing (see below) |

Each send has 10 seconds to succeed, and two retries. A channel's secrets (tokens, keys, headers) are never shown again.

SMS notifications, planned for the Pro and Entreprise plans (€0.10 excl. VAT each), are not open yet.

### Ticketing tools

Settings › **Ticketing** connects GLPI, ServiceNow, Jira (Cloud or Data Center, Jira Service Management included), iTop, Znuny (or OTRS Community) and Redmine. HYPHA opens three kinds of tickets there:

- **Problems**: add the tool as a channel to the monitors that should open tickets. One ticket per monitor and group while it is not resolved. By default only an alert opens one; the “Warning and alert” setting adds warnings and missing data.
- **Declared incidents**: the **Incidents** box of a tool opens a ticket there for each declared incident (see [Incidents](/en/docs/incidents/)), whatever its severity. Each status change adds a note; resolving the incident resolves the ticket. An incident's tickets show on its page.
- **Maintenances**: with the maintenance box, each scheduled maintenance becomes a **change** (see [Downtimes](/en/docs/downtimes/)), with its window. An edit adds a note; the end of the window or deleting the maintenance closes it (ServiceNow and iTop: a note only, closing a change stays with their change process). A maintenance already over when created opens nothing; a recurring maintenance opens a single change.

The title carries a stable reference (`[HYPHA-1a2b3c4d5e]`), also written to the ServiceNow correlation field and as a Jira label. Following notifications (reminder, escalation, flapping, repeat) add a note to the open ticket. On recovery, HYPHA resolves the ticket, then reads it back: a resolution the tool did not take is shown as an error.

**Tracking**: every two minutes, HYPHA reads back each open ticket. Number, status and assignee show on the problem, on the incident and in Settings › Ticketing. A ticket closed by hand in the tool never closes the alert; a recovery that could not be sent is caught up at this read.

Nothing is lost when the tool is unreachable: the request waits in HYPHA's queue, retried after 1, 2, 5, 15, 30 then 60 minutes (or the delay the tool asks for) for 24 hours. Before each creation, HYPHA searches the tool for the reference: a send cut after creation picks up the existing ticket instead of opening a second one. **Send a test** opens a ticket, adds a note and resolves it at once.

| Tool | Access | What HYPHA does |
|---|---|---|
| GLPI | REST API address (`apirest.php`), application token, a user's API token (Preferences › Remote access keys), preferably a service account with the Technician profile | ticket (incident or request), followups, solution (status “Solved”); maintenance as a change, solved at the end. Urgency from the monitor's priority. Optional: entity, ITIL category, request source |
| ServiceNow | instance address, account and password or OAuth client; itil role | incident, work notes, configurable resolution state and code (empty code: an active code of the instance); maintenance as a change request (`change_request`, configurable type), note at the end |
| Jira | site address, API token (Cloud) or personal access token (Data Center), project key | issue of the chosen type (optional types for incidents and maintenances), comments, transition to a done status |
| iTop | address, account with the “REST Services User” profile, organization, team and agent | user request (or incident, configurable class), private log; on recovery, assignment to the team and agent (iTop does not resolve a new request) then resolution; maintenance as a normal change, note at the end, closing left to the change process |
| Znuny | address ending in `/otrs`, agent and password, existing customer user, web service imported from the GenericTicketConnectorREST template | ticket in the chosen queue with an internal article, internal articles afterwards, configurable close state (“closed successful”); maintenance as a ticket of the chosen type. Read-backs go through a Znuny session: the password never appears in an address |
| Redmine | address, API key (REST web service enabled), project | issue of the chosen tracker, notes, closed status; maintenance as an issue dated with the window |

GLPI, iTop, Znuny and Redmine accept an http address for a tool on your network; ServiceNow and Jira require https. A tool on a private network is reached only if the workspace allows private targets (self-hosting).

Tested in December 2026 against Jira Cloud, a ServiceNow developer instance (account with the itil role only), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 and Redmine 6.1.7: for each, channel test, declared incident opened then resolved, maintenance opened as a change then closed, assignment made in the tool then read back. Jira: a real alert opened a ticket within 30 seconds, and a ticket closed by hand was read back without closing the alert. ServiceNow: “Solution provided” no longer exists on that instance; left empty, the resolution code is taken from the codes the instance accepts.

## Escalations

In a monitor's options: if a group stays non-OK and unacknowledged after a delay (for example 15 minutes), HYPHA notifies other channels, with their own message. Several steps can follow each other.

## Scheduled reports

**Settings › Reports** sends by email, on the chosen schedule:

- a **summary**: host availability, alerts by priority, noisiest monitors, problem duration, SLOs, incidents, hosts that appeared or disappeared, pending security updates, certificates to renew within 30 days;
- the **SLO status**;
- a **dashboard** rendered as values and small charts.

Each report has a preview and a send-now button.
