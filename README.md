<!-- header:begin (generated from project metadata) -->
<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/seb5594/hass-perdis_roster-integration/main/custom_components/perdis_roster/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/seb5594/hass-perdis_roster-integration/main/custom_components/perdis_roster/brand/logo@2x.png" alt="PERDIS Duty Roster" width="344" height="160">
  </picture>
</h1>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=seb5594&amp;repository=hass-perdis_roster-integration&amp;category=integration"><img src="https://img.shields.io/static/v1?label=HACS%20%C2%B7%20Marketplace&amp;message=Add%20integration&amp;color=41BDF5&amp;logo=homeassistantcommunitystore&amp;logoColor=white&amp;style=for-the-badge" alt="HACS · Marketplace" height="28"></a>
  <a href="https://github.com/seb5594/hass-perdis_roster-integration/actions/workflows/compat.yml"><img src="https://img.shields.io/static/v1?label=home%20assistant&amp;message=%E2%89%A5%202023.7.0&amp;color=1877A5&amp;style=for-the-badge" alt="home assistant" height="28"></a><br>
  <a href="https://github.com/seb5594/hass-perdis_roster-integration/releases/tag/2026.12.16.6"><img src="https://img.shields.io/static/v1?label=integration%20version&amp;message=2026.12.16.6&amp;color=1877A5&amp;style=for-the-badge" alt="integration version" height="28"></a>
  <a href="https://github.com/seb5594/hass-perdis_roster-integration/releases"><img src="https://img.shields.io/github/downloads/seb5594/hass-perdis_roster-integration/2026.12.16.6/total?label=downloads&amp;color=1877A5&amp;style=for-the-badge" alt="downloads" height="28"></a><br>
  <a href="https://github.com/seb5594/hass-perdis_roster-integration/forks"><img src="https://img.shields.io/github/forks/seb5594/hass-perdis_roster-integration?label=forks&amp;style=flat" alt="forks" height="20"></a>
  <a href="https://github.com/seb5594/hass-perdis_roster-integration/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/seb5594/hass-perdis_roster-integration/ci.yml?branch=main&amp;label=checks&amp;style=flat" alt="checks" height="20"></a>
  <img src="https://img.shields.io/static/v1?label=tests&amp;message=74%20passed&amp;color=2F855A&amp;style=flat" alt="tests" height="20">
  <a href="https://github.com/seb5594/hass-perdis_roster-integration/issues"><img src="https://img.shields.io/github/issues/seb5594/hass-perdis_roster-integration?label=issues&amp;style=flat" alt="issues" height="20"></a><br>
  <a href="https://paypal.me/seb5594"><img src="https://img.shields.io/static/v1?label=Support&amp;message=PayPal&amp;color=0070BA&amp;logo=paypal&amp;logoColor=white&amp;style=for-the-badge" alt="PayPal" height="24"></a>
  <a href="https://buymeacoffee.com/seb5594"><img src="https://raw.githubusercontent.com/seb5594/Home-Assistant-Apps/473dc258f963096745aac327df54950eb9b59066/.github/assets/support-beer.svg" alt="Buy me a beer" height="24"></a><br>
  <a href="https://github.com/seb5594/hass-perdis_roster-integration#license"><img src="https://img.shields.io/github/license/seb5594/hass-perdis_roster-integration?label=license&amp;style=flat" alt="license" height="20"></a>
</p>
<!-- header:end -->

**🇬🇧 English** · [🇩🇪 Deutsch](README.de.md)

I wanted my duty roster in Home Assistant: when I have to get up, when the shift starts, how long
the rest will be – without opening the portal all the time. So I built this integration. If you
feel the same, feel free to use it.

PERDIS is the staff scheduling system many bus and tram companies in Germany, Austria and the
Netherlands use. Drivers see their roster in the **WebComm** portal in the browser or in the
**AppComm** app. This integration signs in to the portal with **your own account** and reads what
you see there. That turns into sensors, a calendar, triggers for automations and a dashboard card
that is built for the phone first.

> [!IMPORTANT]
> ### I have nothing to do with PERDIS or INIT – 0 % so far
> This is a private hobby project. I don't work for INIT Mobility Software Solutions GmbH (the
> provider of MOBILE-PERDIS, including WebComm and AppComm), I'm not a partner, and I have neither
> documentation nor inside knowledge.
>
> - The integration only reads what the portal shows you in the browser after you sign in. There
>   is no official interface, and a portal update can break it at any time.
> - INIT and your transit company have neither checked, endorsed nor supported it.
> - Use it with your own account only, and follow the rules of your employer.
> - It does not replace the official roster. When in doubt, what the portal says counts.
> - Use it at your own risk.
>
> *PS: If someone at INIT happens to read this and has a spot open on the team – I'd be curious. 😉
> No pressure, honestly.*

<p align="center">
  <img src="https://raw.githubusercontent.com/seb5594/hass-perdis_roster-integration/main/.github/images/master-card-en.png" alt="The all-in-one card at the width of a phone: the next shift on the left, the roster on the right" width="860">
</p>
<p align="center"><sub>The all-in-one card at the width of a phone. All data in the picture is made up.</sub></p>

## 📑 Contents

- [🚀 Quick start](#-quick-start)
- [✨ Features](#-features)
- [🚌 Transit companies](#-transit-companies)
- [📋 Requirements](#-requirements)
- [📦 Installation](#-installation)
- [⚙️ Setup](#️-setup)
- [🎛️ Options](#️-options)
- [🃏 Dashboard cards](#-dashboard-cards)
- [📱 Phone first](#-phone-first)
- [🧩 Optional extras](#-optional-extras-from-hacs)
- [📊 Entities](#-entities)
- [⚡ Automations](#-automations)
- [🛠️ Services](#️-services)
- [📱 AppComm (PERDIS mobile)](#-appcomm-perdis-mobile)
- [🧠 How it works](#-how-it-works)
- [🔒 Privacy](#-privacy)
- [🩺 Troubleshooting](#-troubleshooting)
- [🤝 Contributing](#-contributing)
- [⚖️ Disclaimer](#️-disclaimer)

## 🚀 Quick start

1. **Install.** Add this repository in HACS and download it (details under
   [Installation](#-installation)).
2. **Restart Home Assistant.** This is not a formality: only then the new version runs (and the new
   cards are served). Which version is running is shown on the device page of the integration.
3. **Add the integration.** *Settings → Devices & services → Add integration → PERDIS.*
4. **Pick your company** and sign in with your **personnel number and password** – the same as in the portal.
5. **Add the card.** Edit a dashboard → *Add card* → **PERDIS · All-in-one**. No entity IDs, no YAML.

## ✨ Features

- 🚌 **Pick your company from a list.** The setup dialog knows the portal address of several
  transit companies. Others are entered by hand; any address you copy from the browser works.
- 🕐 **Next shift at a glance**: duty number, start and end, reporting point, lines, a countdown
  and whether it is an early, day, late, night or split shift.
- ⏰ **Derived times**: when to get up and when to leave, worked out from your own lead time and
  way to work.
- 😴 **Rest check**: the rest between two shifts, with a warning when it is shorter than the
  minimum you set (11 hours by default, as in EU regulation 561/2006).
- 📅 **Days ahead**: today and tomorrow, the next day off, working days in a row, the next free
  weekend and how many free weekends the roster holds.
- ⏱️ **Planned hours** of the current week and month, counted per shift type.
- 💼 **Accounts**: overtime balance, target and actual time, vacation left (and left after the
  planned vacation), weekend points ("WE-Punkte") and how far you are from the group average.
- 🔔 **Roster changes** are detected on every refresh and reported as a notification, as an event
  and in a sensor that lists them.
- ⚡ **Device triggers** for the automation editor: *time to get up*, *time to leave*, *shift
  started*, *shift ended*, *free weekend started*, *roster changed* – announced to the second.
- 🗓️ **Calendar** with every shift and day off, for the calendar dashboard and calendar triggers.
- 🃏 **Dashboard cards** that register themselves: one all-in-one card with tabs or each view on
  its own – built for the phone first.
- 💾 **Works through maintenance windows**: the last roster is cached and stays available while
  the portal is down.
- 🌍 **German and English** throughout: setup, entities, cards, notifications and calendar. The setup dialog and the entity names are also available in **Dutch**; other languages fall back to English.
- 🪶 **Light**: no extra Python packages, one portal request sequence every 30 minutes, the cache is
  only written to disk when the roster really changed.

## 🚌 Transit companies

These companies run a public PERDIS WebComm portal. Each address was checked by opening its login
page in November 2026.

| Company | Region | Portal |
| --- | --- | --- |
| BOGESTRA | Bochum / Gelsenkirchen 🇩🇪 | `https://webcomm.bogestra.de/WebComm/` |
| DVG Duisburger Verkehrsgesellschaft | Duisburg 🇩🇪 | `https://perdis.dvv.de/WebComm/` |
| ICB In der City Bus | Frankfurt am Main 🇩🇪 | `https://perdis-info.icb-ffm.de/WebComm/` |
| NVG | nvgweb.de 🇩🇪 | `http://nvgweb.de/WebComm/` ² |
| RegioBus Hannover | Region Hannover 🇩🇪 | `https://perdis.regiobus.de/WebComm/` |
| RET Rotterdamse Elektrische Tram | Rotterdam 🇳🇱 | `https://perdismobcomm.ret.nl/WebComm/` |
| Rheinbahn | Düsseldorf 🇩🇪 | `https://webcom.rheinbahn.de/WebComm/` |
| rnv Rhein-Neckar-Verkehr | Mannheim / Heidelberg / Ludwigshafen 🇩🇪 | `https://fahrerauskunft.rnv-online.de/WebComm/` |
| Ruhrbahn | Essen / Mülheim 🇩🇪 | `https://perdisweb.ruhrbahn.de/WebComm/` ² |
| Salzburg AG Verkehr | Salzburg 🇦🇹 | `https://perdis.salzburg-ag.at/WebComm/` |
| Stadtwerke Bielefeld | Bielefeld 🇩🇪 | `https://anwendungen.stadtwerke-bielefeld.de/WebComm/` |
| Stadtwerke Hamm | Hamm 🇩🇪 | `https://perdis.stadtwerke-hamm.de/WebComm/` |
| Stadtwerke Münster | Münster 🇩🇪 | `https://verkehr.stadtwerke-muenster.de/WebComm/` |
| Tower Transit Singapore | Singapore 🇸🇬 | `https://perdis.towertransit.sg/WebComm/` |
| Transdev / Connexxion | Nederland 🇳🇱 | `https://diensten1.transdev.nl/WebComm/` |
| ÜSTRA Hannoversche Verkehrsbetriebe | Hannover 🇩🇪 | `https://wbc.uestra.de/WebComm/` |
| VGF Verkehrsgesellschaft Frankfurt | Frankfurt am Main 🇩🇪 | `https://perdis-info.vgf-ffm.de/WebComm/` |
| WSW mobil | Wuppertal 🇩🇪 | `https://service.wsw-online.de/WebComm/` ¹ |
| WVV Würzburger Versorgungs- und Verkehrs-GmbH | Würzburg 🇩🇪 | `https://perdisapp.wvv.de:1443/WebCommprod/` ² |

¹ The portal answered "temporarily unavailable" on the day of the check.

² The address was given to me, but I could not open it from here (connection reset). If it does not work for you, please [tell me](https://github.com/seb5594/hass-perdis_roster-integration/issues).


🔎 **Your company is missing?** Choose *Enter the portal address myself* and paste the address you
open in the browser. A plain host name such as `perdis.example.org` works too; the integration
adds `/WebComm/` itself. If it works, please [tell me](https://github.com/seb5594/hass-perdis_roster-integration/issues)
so the company can be added to the list.

## 📋 Requirements

- 🏠 Home Assistant **2023.7** or newer. The CI checks every release since then; last tested up to
  **2026.9**.
- 👤 Your own account for the WebComm portal of your company (personnel number or user name and
  password) – the same you use in the browser.
- 🌐 Home Assistant must be able to reach the portal. Some companies only allow access from their
  own network; then the integration can't reach it either.
- 📦 **HACS** is the most convenient way to install, but not required (you can install by hand).
- 🧩 **Nothing else.** The cards work with Home Assistant alone. Only a few
  [optional extras](#-optional-extras-from-hacs) need additional cards from HACS – and they are off
  by default.

## 📦 Installation

### HACS / Marketplace (recommended)

1. Click the **HACS · Marketplace** button at the top of this page, or open **HACS** (Home
   Assistant 2026.10 and older) or **Settings → Marketplace** (2026.11 and newer) and search for
   **PERDIS**. If it is not found, add
   `https://github.com/seb5594/hass-perdis_roster-integration` as a custom repository of the
   category *Integration* first.
2. Download it.
3. **Restart Home Assistant** – also after every later update. Until the restart the old version
   keeps running, and the browser keeps getting the old cards.

### Manual

1. Download `perdis_roster.zip` from the [latest release](https://github.com/seb5594/hass-perdis_roster-integration/releases/latest).
2. Unpack it into `config/custom_components/perdis_roster/`, so that `manifest.json` ends up in that folder.
3. Restart Home Assistant.

## ⚙️ Setup

1. **Settings → Devices & services → Add integration** and search for **PERDIS**.
2. Choose how to find your portal:
   - 🚌 **Pick my transit company from the list**, or
   - ✍️ **Enter the portal address myself** – paste the address from the browser (a plain host name
     works too; the integration adds `/WebComm/` itself). Leave *Kind of portal* on **WebComm**
     unless your company gave you an AppComm service address (see [AppComm](#-appcomm-perdis-mobile)).
3. Enter your **user name / personnel number** and **password**. The title names the connection,
   e.g. "PERDIS WebComm · Sign in to …". The dialog signs in once to check them; a few seconds
   later the roster appears.
4. **Set your times** (*Configure* on the entry): how long before the shift you get up (90 min) and
   how long your way to work is (30 min). That gives the wake-up and leave-home times.

The account is named **short name - personnel number** for a company from the list, e.g. **VGF -
12345**. With an address you entered yourself it is named after the personnel number and surname
(the surname is read from the portal header), and when the portal shows no name, the number alone.

Several accounts (for example of a couple who both drive) can be added side by side; each gets
its own device with its own entities.

When you change your password in the portal, Home Assistant shows a **repair notice** and asks
for the new one – no need to remove the integration.

> [!TIP]
> **A message to your phone (WhatsApp too):** *Configure → Action on roster changes* is Home
> Assistant's full action editor. Pick your notification service or a script there and enter
> `{{ title }}` as the *title* and `{{ message }}` as the *message* – you get exactly the text
> Home Assistant shows itself.

## 🎛️ Options

**Settings → Devices & services → PERDIS Duty Roster → Configure**

| Option | Default | What it does |
| --- | --- | --- |
| ⏰ Wake up before the shift | 90 min | Gives the wake-up time and its trigger |
| 🚗 Way to work | 30 min | Gives the leave-home time and its trigger |
| 😴 Minimum rest between shifts | 11 h | A shorter rest switches on *Short rest* |
| 🔔 Notify me about roster changes | on | Shows a notification for every change |
| 🔄 Check the portal every | 30 min | How often the portal is asked (10–360 min) |
| ➡️ Days ahead | 42 | How far ahead the roster is read |
| ⬅️ Days to keep in the past | 7 | Past days that stay in the calendar |
| 🕐 Fetch exact shift times for this many days ahead | 10 | On portals that show only a duty number per day, each shift's detail page gives its real times, places and lines. One extra request per working day; 0 turns it off |
| 👤 Employee (person) | – | A person entity the roster belongs to; passed to your notification/script |
| 🔔 Action on roster changes | – | The full Home Assistant action editor: pick a service (a `notify.…` or a `script.…`) and fill in its fields, or build a sequence. Enter `{{ title }}` and `{{ message }}` to pass on what the notification shows; `{{ changes }}`, `{{ person }}` and `{{ entry_id }}` are available too |
| 📅 Calendar: one entry per shift leg | on | Splits each shift into one calendar entry per leg (a drive by line and course, a break as a break); off keeps one entry with the legs in the text |

> [!TIP]
> If your portal's month view shows only the duty number (no times), the exact start, end, reporting
> points and lines come from each shift's detail page and appear on the next shift and in the
> calendar. Use the *Fetch exact shift times* option to control how far ahead that happens.

The folded section **Pages of the portal (advanced)** is only needed for unusual portals. The
integration finds the roster, account and weekend points pages in the portal menu by itself; if
one is not found (see [Troubleshooting](#-troubleshooting)), enter its path here, e.g.
`Dienstplan.aspx`.

## 🃏 Dashboard cards

The cards are part of the integration and register themselves – there is **no resource to add**.
Edit a dashboard, click **Add card** and search for **PERDIS**. Every card has a **visual editor**
with grouped sections (*Content*, *Appearance*, *Behaviour*), so you never need to write YAML.
Without settings a card shows the first PERDIS account.

> **Not finding the cards in the picker?** They load as a frontend module, so they never appear
> under *Settings → Dashboards → Resources* – that list is only for resources you add by hand.
> After installing or updating, **reload the browser with the cache cleared** (Ctrl/Cmd + Shift + R),
> because Home Assistant and the browser cache frontend modules. Still nothing? Reload the
> integration under *Settings → Devices & services*, check the log for the line
> `PERDIS dashboard cards served from …`, and – only as a last resort – add the resource by hand
> under *Settings → Dashboards → Resources*: URL `/perdis_roster_static/perdis-cards.js`, type
> *JavaScript Module*.

| Card | Shows |
| --- | --- |
| 🧩 `perdis-card` | **All-in-one**: a tab bar over the cards below (next shift, shift browser, roster, accounts, calendar, duty swaps). Switch tabs on and off and reorder them in the editor. The header shows your operator as a badge; set `logo` to your own image (e.g. `/local/logo.png`) to show a logo instead. Next to it: **PERDIS WebComm** (or AppComm), a round **refresh** button and an **open** button — it opens your portal, or whatever you put into `open_url` (an address, or `app://package.name` to start an app in the Android Companion app); turn it off with `show_open: false`. Installed as a PWA, the portal opens in that app |
| 🕐 `perdis-shift-card` | The next shift: duty, shift type, countdown, times, reporting point, lines, wake-up and leave-home time, rest warning, progress while it runs |
| 📋 `perdis-roster-card` | The coming days grouped by calendar week, colored by type, with changed days marked |
| 💼 `perdis-accounts-card` | Overtime, vacation, weekend points against the average, free weekends and the planned hours of the week or month |
| 🧾 `perdis-shift-detail-card` | The shifts to page through, each leg as a real table: from → to, time, line, course and relief, with the breaks merged |
| 🗓️ `perdis-calendar-card` | A month calendar of your shifts; finds the calendar entity by itself |
| 🔁 `perdis-swap-card` | The open duty swaps the portal shows |

Everything can be tuned in the editor (or in YAML). Options shared by all cards:

| Option | Default | What it does |
| --- | --- | --- |
| `device_id` | first account | Which PERDIS account the card shows |
| `title` | card name | A custom header title |
| `icon` | `mdi:bus-clock` | A custom header icon |
| `show_header` | `true` | Hide the header for a bare card |
| `accent` | by shift type | An accent colour (RGB), overriding the type colour |
| `tap_action` | more-info | A full Lovelace action (`more-info`, `navigate`, `url`, `perform-action`, `none`) |

<details>
<summary>🧩 All-in-one card options</summary>

| Option | Default | What it does |
| --- | --- | --- |
| `tabs` | shift, roster, accounts, calendar | Which tabs and in which order: `shift`, `detail`, `roster`, `accounts`, `calendar`, `swaps`. In the editor with ticks and arrows |
| `logo` | – | Address of your own image (e.g. `/local/logo.png`) instead of the name badge |
| `show_open` | `true` | Show the **PERDIS** button that opens your portal |
| `open_url` | your portal | Your own target for the button: an address, or `app://package.name` to start an app in the Android Companion app |
| `show_trend` / `trend_days` | off / `14` | [Extra](#-optional-extras-from-hacs): time account trend |
| `use_calendar_card_pro` / `calendar_days` | off / `14` | [Extra](#-optional-extras-from-hacs): calendar as a list |

```yaml
type: custom:perdis-card
tabs: [shift, roster, accounts, calendar]
open_url: https://perdis.example.org/WebComm/
```

</details>

<details>
<summary>🕐 Shift card options</summary>

| Option | Default | What it does |
| --- | --- | --- |
| `show_facts` | all | Which fact tiles to show (in this order): `wake_up`, `leave_home`, `duration`, `breaks`, `paid`, `rest` |
| `show_location` | `true` | Show the reporting point |
| `show_lines` | `true` | Show the line badges |
| `show_countdown` | `true` | Show the countdown pill |
| `show_progress` | `true` | Show the progress bar while on duty |

```yaml
type: custom:perdis-shift-card
accent: [123, 97, 255]
show_facts: [wake_up, rest]
show_lines: false
```

</details>

<details>
<summary>📋 Roster card options</summary>

| Option | Default | What it does |
| --- | --- | --- |
| `days` | `14` | How many days to list (3–42) |
| `hide_types` | – | Day types to hide, e.g. `[free, vacation]` |
| `show_days_off` | `true` | Shortcut: `false` hides days off, vacation and time off |
| `group_by_week` | `true` | Group the days under calendar week headers |
| `compact` | `false` | Tighter rows without the second line |
| `show_location` / `show_lines` / `show_tags` | `true` | Show the reporting point, the lines, the tags |
| `highlight_today` | `true` | Highlight today's row |

```yaml
type: custom:perdis-roster-card
days: 21
hide_types: [free, vacation, compensation]
compact: true
group_by_week: false
```

</details>

<details>
<summary>💼 Accounts card options</summary>

| Option | Default | What it does |
| --- | --- | --- |
| `show_tiles` | 6 tiles | Which tiles and in which order: `overtime`, `daily`, `vacation`, `weekend_points`, `free_weekends`, `planned_week`, `planned_month` |
| `columns` | `0` (auto) | Fix the number of columns (1–4) |
| `show_trend` / `trend_days` | off / `14` | [Extra](#-optional-extras-from-hacs): time account trend |

```yaml
type: custom:perdis-accounts-card
show_tiles: [overtime, weekend_points, planned_month]
columns: 3
device_id: 0123456789abcdef0123456789abcdef  # optional, for a second account
```

</details>

<p align="center">
  <img src="https://raw.githubusercontent.com/seb5594/hass-perdis_roster-integration/main/.github/images/cards-de-dark.png" alt="The cards in German with a dark theme" width="860">
</p>

## 📱 Phone first

I look at my roster almost only on the phone, so the cards are built for that first and for tablet
and desktop second:

- 👆 **Big tap targets** and actions with a word under the symbol instead of a bare icon:
  *Refresh* asks the portal right now, *PERDIS* opens it.
- 📏 The header wraps on very narrow screens instead of squeezing the text away. I checked it at
  320, 360 and 390 pixels wide.
- 👉 The tabs of the all-in-one card swipe sideways.
- 🗣️ **Numbers in words**: "1 hour 14 minutes", "in 2 days" – with the right singular and
  plural, so you don't have to do the maths.
- 🌐 If the portal is installed as a **PWA** ("Add to home screen"), the *PERDIS* button opens it in
  that app, provided Android has registered the app for that address.
- ♻️ After an update the Companion app sometimes still shows the old card. Then reset the frontend
  cache (under *Troubleshooting*, depending on the app version), see
  [Troubleshooting](#-troubleshooting).

## 🧩 Optional extras (from HACS)

Everything above runs on Home Assistant alone – **you don't have to install anything.** A few
extras draw with cards from the community, though, so they need something additional from HACS
(listed there under *Frontend*, in newer HACS versions *Dashboard*; they are not integrations).
**All extras are off by default.**

| Extra | What it does | Needs from HACS | Switch on |
| --- | --- | --- | --- |
| 📈 Time account trend | A line of your time account over the last days under the accounts tiles | [mini-graph-card](https://github.com/kalkih/mini-graph-card) | *Accounts* panel: `show_trend`, length with `trend_days` |
| 🗒️ Calendar as a list | A clearer list of your shifts instead of Home Assistant's own calendar card | [Calendar Card Pro](https://github.com/alexpfau/calendar-card-pro) | *Calendar* panel: `use_calendar_card_pro`, length with `calendar_days` |

How it works:

1. Install the card from HACS and reload the page.
2. Open the PERDIS card in the editor → section **Extras**. Switch the extra on there.
3. If the card from HACS is **not** installed, the switch stays greyed out and says what is
   missing. The editor checks that in the browser every time it is opened; if you install the card
   later, it catches up by itself. If an extra is `true` in YAML but the card is missing, the PERDIS
   card shows a small note instead of an error.

These extras are available in the **all-in-one card** and in the individual card. The time account
trend draws the sensor *Overtime balance (hours)* (diagnostic group).

> [!NOTE]
> To be honest: the extras are less tested than the rest. I know the options of the other cards
> from their documentation but cannot try every version of them. If something goes wrong, simply
> leave the extra off or [tell me](https://github.com/seb5594/hass-perdis_roster-integration/issues).

## 📊 Entities

> [!NOTE]
> Only the sensors a portal can actually fill are created. At setup the integration probes which
> pages your portal serves and which account values it returns; a portal that does not expose, for
> example, weekend points simply shows no weekend-point sensors instead of a row of "unknown". Add
> the integration again (reload) after your operator unlocks a new feature.

All entities belong to one device per account. The entity IDs below assume an account named
*Rheinbahn (4711)* and Home Assistant in English; yours start with the name of your account.

### 🕐 Next shift

| Entity | Example | Notes |
| --- | --- | --- |
| `sensor.…_next_shift` | `4711` | Running or next shift. Attributes: date, start, end, places, lines, hours, category, minutes until start/end, wake-up and leave-home time, rest before |
| `sensor.…_next_shift_start` / `_end` | timestamp | Show as relative time ("in 5 hours") |
| `sensor.…_next_shift_location` | `Betriebshof Musterstadt` | Reporting point |
| `sensor.…_next_shift_type` | `early` | early, day, late, night or split |
| `sensor.…_wake_up_time` | timestamp | Shift start minus your wake-up lead |
| `sensor.…_leave_home` | timestamp | Shift start minus your way to work |
| `sensor.…_rest_before_next_shift` | `1 day 3 hours 20 minutes` | End of the previous shift until the start of the next, in days, hours and minutes (the hours are in the `hours` attribute) |

### 📅 Days

| Entity | Example | Notes |
| --- | --- | --- |
| `sensor.…_today` / `_tomorrow` | `work` | Duty, reserve, training, day off, vacation, time off in lieu, sick leave |
| `sensor.…_next_day_off` | `2026-11-26` | Today when you are off |
| `sensor.…_days_until_day_off` | `3 d` | |
| `sensor.…_working_days_in_a_row` | `3 d` | From today until the next day off |
| `sensor.…_next_free_weekend` | `2026-11-28` | Saturday of the next weekend with both days off |
| `sensor.…_free_weekends_ahead` | `2` | Free weekends in the roster you can see |
| `sensor.…_planned_hours_this_week` / `_month` | `38.5 h` | Attributes count the duties per type and shift category |

### 💼 Accounts

| Entity | Example | Notes |
| --- | --- | --- |
| `sensor.…_overtime_balance` | `14:30` | As in the portal (hours:minutes). Attributes: the same as a decimal (`hours`), target and actual hours, every balance the portal shows |
| `sensor.…_overtime_balance_hours` | `14.5 h` | The same as a plain number, for graphs and automations (diagnostic) |
| `sensor.…_time_account_today` | `-0.5 h` | Today's day on the daily-values page; attributes: target, actual and running account hours, plus the last ten days |
| `sensor.…_vacation_left` | `12.5 d` | Attributes: planned days, entitlement, days left after the planned vacation |
| `sensor.…_weekend_points` | `38.5 pts` | Attributes: group average, recent entries |
| `sensor.…_weekend_points_vs_average` | `-3.5 pts` | Negative: fewer points than your group |
| `sensor.…_free_weekends_this_year` | `7` | As counted by the portal |

### 🔎 Yes / no

| Entity | On when |
| --- | --- |
| `binary_sensor.…_on_duty` | A shift is running |
| `binary_sensor.…_day_off_today` / `_tomorrow` | The day is off, vacation or time off in lieu |
| `binary_sensor.…_split_shift_today` | Today's duty has a long break in between |
| `binary_sensor.…_short_rest` | The rest before the next shift is shorter than your minimum |
| `binary_sensor.…_portal` | The last refresh reached the portal (diagnostic) |

### 🗂️ Lists and calendar

| Entity | Notes |
| --- | --- |
| `sensor.…_roster` | Number of days in the next six weeks; the `days` attribute feeds the roster card |
| `sensor.…_roster_changes` | Changes of the last 14 days, each with a readable summary |
| `sensor.…_last_refresh` | Last successful refresh, last error and the pages found (diagnostic) |
| `sensor.…_roster_records` | Longest shift, earliest start and latest end of the loaded roster (diagnostic) |
| `sensor.…_detailed_shifts` | How many of the upcoming shifts have their leg-by-leg detail (diagnostic) |
| `button.…_refresh_roster` | Asks the portal right now; the same as the `perdis_roster.refresh` action |
| `calendar.…_duties` | Shifts as timed entries, days off and absences as all-day entries |

Long lists are kept out of the recorder database, so the history stays small.

## ⚡ Automations

### Device triggers

In the automation editor choose **Device → your PERDIS account**. The triggers fire at the exact
second; nothing is polled:

| Trigger | When |
| --- | --- |
| ⏰ Time to get up | Shift start minus the wake-up lead |
| 🚗 Time to leave | Shift start minus the way to work |
| ▶️ Shift started / ⏹️ Shift ended | At the start and end of every shift |
| 🎉 Free weekend started | Saturday 00:00 of a weekend with both days off |
| 🔔 Roster changed | When a refresh finds a change |

### Events

Every moment is also an event on the bus, `perdis_roster_event`, with `type` (the trigger names above:
`wake_up`, `leave_home`, `shift_started`, `shift_ended`, `free_weekend_started`,
`schedule_changed`), `device_id`, `entry_id` and the `duty`. Roster changes add `changes` and a
readable `summary`.

<details>
<summary>⏰ Wake-up light 10 minutes before the alarm</summary>

```yaml
alias: Wake-up light before an early shift
triggers:
  - trigger: template
    value_template: >
      {{ states('sensor.rheinbahn_4711_wake_up_time') not in ['unknown', 'unavailable']
         and now() >= states('sensor.rheinbahn_4711_wake_up_time') | as_datetime - timedelta(minutes=10) }}
conditions:
  - condition: state
    entity_id: sensor.rheinbahn_4711_next_shift_type
    state: early
actions:
  - action: light.turn_on
    target:
      entity_id: light.bedroom
    data:
      brightness_pct: 30
      transition: 600
```

</details>

<details>
<summary>📱 Push message when the roster changes</summary>

```yaml
alias: Tell me about roster changes
triggers:
  - trigger: event
    event_type: perdis_roster_event
    event_data:
      type: schedule_changed
actions:
  - action: notify.mobile_app_my_phone
    data:
      title: Roster changed
      message: "{{ trigger.event.data.summary | join('\n') }}"
```

</details>

<details>
<summary>🌡️ Heat the flat up before the end of the shift</summary>

```yaml
alias: Warm flat after the shift
triggers:
  - trigger: template
    value_template: >
      {{ is_state('binary_sensor.rheinbahn_4711_on_duty', 'on')
         and now() >= states('sensor.rheinbahn_4711_next_shift_end') | as_datetime - timedelta(minutes=45) }}
actions:
  - action: climate.set_preset_mode
    target:
      entity_id: climate.living_room
    data:
      preset_mode: comfort
```

</details>

<details>
<summary>😴 Warn the evening before a short rest</summary>

```yaml
alias: Short rest ahead
triggers:
  - trigger: state
    entity_id: binary_sensor.rheinbahn_4711_short_rest
    to: "on"
actions:
  - action: notify.mobile_app_my_phone
    data:
      message: >
        Only {{ states('sensor.rheinbahn_4711_rest_before_next_shift') }} of rest before
        duty {{ states('sensor.rheinbahn_4711_next_shift') }}. Go to bed early!
```

</details>

## 🛠️ Services

| Service | What it does |
| --- | --- |
| `perdis_roster.refresh` | Asks the portal now instead of waiting for the next check. Optional `config_entry_id` |
| `perdis_roster.get_duties` | Returns the duties between `start_date` and `end_date` (default: two weeks from today) and the planned hours, for scripts and notifications |

```yaml
action: perdis_roster.get_duties
data:
  start_date: "2026-11-23"
  end_date: "2026-11-29"
response_variable: roster
```

### 🔄 Duty swaps

On portals that offer shift swaps, an **Open duty swaps** sensor lists the open offers and the
period new requests may cover, and the **PERDIS: duty swaps** dashboard card shows them at a glance.
This is read-only for now; entering and answering swaps from Home Assistant will follow once it is
fully tested against a live portal. Portals without a swap page simply do not get the sensor or card.

## 📱 AppComm (PERDIS mobile)

Besides WebComm, PERDIS offers the **AppComm** app. Behind it runs a JSON service that each
company has to switch on; INIT does not publish its interface. The integration therefore treats
AppComm as **experimental**:

- Choose *Enter the portal address myself* and **AppComm service (experimental)**.
- The client signs in with a JSON login and accepts a token (sent as `Authorization: Bearer`) or a
  session cookie.
- The paths default to `api/auth/login`, `api/roster`, `api/accounts` and `api/weekend-points`.
  If your company's service uses others, enter them under **Configure → Pages of the portal
  (advanced)**.
- The answers are read flexibly: the list of days is searched anywhere in the answer, and the
  usual field names (`date`/`datum`, `start`/`beginn`, `dutyNumber`/`dienstNr`, …) are understood.

If you know the real endpoints of an AppComm service, an
[issue](https://github.com/seb5594/hass-perdis_roster-integration/issues) with the paths (never your
password or token) helps everyone.

## 🧠 How it works

```text
 WebComm portal ──► client ──► parser ──► snapshot ──► cache (.storage)
   (ASP.NET)        sign in,    tables      duties,        │
                    find pages, by header   accounts,      ▼
                    next month  text        points     change detection ──► notification, event
                                                           │
                                     every minute ◄────────┴──► insights ──► sensors, cards
                                     (no network)                  timers ──► device triggers
```

- **Signing in** works like a browser: the client follows ASP.NET's cookie check, fills the login
  form with its hidden view state and keeps the session cookie. An expired session is renewed
  automatically.
- **Finding the pages**: menus differ per company, so the roster, account and weekend points pages
  are found by the words in the menu links (German, English and Dutch).
- **Reading tables**: columns are recognised by their header text ("Beginn", "Dienstbeginn",
  "Aanvang", …), not by position. Tables without a header are read by what the cells contain.
  Times past midnight such as `25:45` are handled, and so are split shifts.
- **Next month**: when the roster page ends before the period you want, the client presses the
  page's "next" button (up to three times).
- **Insights** are worked out once a minute from the cached roster, without network traffic.
- **Moments** (wake up, shift start, …) are timers set after every refresh, so automations fire on
  the second.

## 🔒 Privacy

- 🔑 Your user name and password are stored in Home Assistant's config entry and only sent to the
  portal address you chose.
- 🏠 The roster stays in your Home Assistant; nothing is sent anywhere else.
- 🧾 The diagnostics download leaves out user name, password, your name, the raw account labels and the names of colleagues in duty swaps.

## 🩺 Troubleshooting

| Problem | What to do |
| --- | --- |
| *The portal did not accept the user name or password* | Sign in in the browser with the same data. Some companies lock an account after several failed attempts. |
| *The portal could not be reached* | Open the address in a browser on the same network as Home Assistant. Some portals are only reachable from the company network. |
| *Not like a PERDIS portal* | Check the address; it must end in the folder of the portal (e.g. `/WebComm/`). |
| Roster stays empty | Open **Last refresh** (diagnostic) and look at the `pages` attribute. If `roster` is missing, enter the path of the roster page in the advanced options. |
| I updated, but everything looks as before | **Restart** Home Assistant. The device page of the integration shows the version that is really running. Then reload the browser with the cache cleared; in the Companion app reset the frontend cache. |
| A new sensor is missing (e.g. *Roster records*) | It is in the **Diagnostic** group of the device page, not under *Sensors*. If it is not there either, the old version is still running (see above). |
| Accounts or weekend points are unknown | Not every company shows them. If they are in the portal under a different name, please open an issue with the label text. |

Download the **diagnostics** (device page → ⋮ → *Download diagnostics*) for an issue. For more
detail, enable debug logging:

```yaml
logger:
  logs:
    custom_components.perdis_roster: debug
```

## 🤝 Contributing

- 🚌 **A company is missing?** Open an issue with the company name and the portal address.
- 📘 **Shared protocol notes.** How the WebComm and AppComm portals behave — the login flow, the
  pages, the labels, the HTML shapes — is written down once in the
  [`perdis-protocol`](https://github.com/seb5594/perdis-protocol) repository. It is vendored here
  as a git submodule under [`perdis-protocol/`](perdis-protocol/); clone with
  `git clone --recurse-submodules …` to get it, and it never lands in the HACS release.
- 🧩 **A page is not understood?** Save it in the browser (*Save page as… → HTML only*), replace
  your name, personnel number and anything personal with dummy values and attach it to an issue.
  The parsers are tested against such pages in `perdis-protocol/fixtures/` (see above).
- 🧪 Tests: `python -m unittest discover -s .github/tests` runs without Home Assistant; the tests in
  `.github/ha_tests/` run inside a real Home Assistant core against a fake WebComm portal.

## ⚖️ Disclaimer

MOBILE-PERDIS is offered by **INIT Mobility Software Solutions GmbH**. PERDIS, MOBILE-PERDIS,
WebComm and AppComm are products and possibly trademarks of that company or of the INIT group. Company names belong to their owners and are only used to point to their
portals. This project is not affiliated with any of them (see the box at the very top). Use it
with your own account only and follow the rules of your employer.

<!-- support:begin (generated, shared text) -->
## Say thanks ☕

I spend a lot of my free time building these projects because I genuinely enjoy turning new Home Assistant ideas into something useful and sharing them with the community. Many of the smart home gadgets I buy end up here sooner or later – preferably local and cloud-free! As much as I enjoy it, there is still a lot of time and work behind each project.

If you like one of my projects or it makes your everyday life a little easier, a GitHub star ⭐, feedback or a hot drink for my next sleepless night would mean a lot to me. Every bit of support keeps me motivated to bring more ideas to life!

[![PayPal](https://img.shields.io/static/v1?label=Support&message=PayPal&color=0070BA&logo=paypal&logoColor=white&style=for-the-badge)](https://paypal.me/seb5594) [![Buy me a beer](https://raw.githubusercontent.com/seb5594/Home-Assistant-Apps/473dc258f963096745aac327df54950eb9b59066/.github/assets/support-beer.svg)](https://buymeacoffee.com/seb5594)
<!-- support:end -->

<!-- license:begin (generated from the license file) -->
## License

[![license](https://img.shields.io/static/v1?label=license&message=MIT&color=5B6770&style=flat)](LICENSE)

Published under the [MIT License](LICENSE).
<!-- license:end -->
