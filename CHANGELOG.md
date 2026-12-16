# Changelog

## 2026.12.16.8

- 🧹 **Trim the diagnostic log noise.** With the cookie-check loop solved, the hop-by-hop
  `Set-Cookie`/`Location` trace and the HTTP ≥ 400 response-body preview that helped pin
  down the Barracuda WAF behaviour are no longer earning their keep in the debug log. The
  request layer logs only what still matters: optional-page misses, session renewals and
  the fall-back onto `/default.aspx` when a redirect would not settle.

## 2026.12.16.7

- 🍪 **Own the `Cookie` header on every WebComm request.** The `.6` log pinpointed the real
  loop cause: the server kept setting `AspxAutoDetectCookieSupport=1` and its WAF companion
  `BNES_AspxAutoDetectCookieSupport=…` and immediately redirected back to the same
  cookie-check URL because the next hop never carried the cookies the server had just set.
  aiohttp's `cookies=` parameter double-quotes any value that contains a `=`, so the
  raw-Base64 `BNES_*` value reached ASP.NET wrapped in `"…"` and ASP.NET read
  `AspxAutoDetectCookieSupport` as something other than the literal `1` it checks for. The
  request layer now builds the `Cookie` header itself from the private store and clears
  the shared Home Assistant cookie jar for the portal host after every hop, so aiohttp
  cannot slip a second, quoted copy in. Verbatim cookie values settle the cookie-check
  redirect on the first try the way a real browser does.

## 2026.12.16.6

- 🪪 **Chrome client-hint headers for the WAF signature check.** The `.5` log confirmed the
  GET flow was clear but the login POST still tripped the Barracuda block page: Chrome
  sends `sec-ch-ua`, `sec-ch-ua-mobile` and `sec-ch-ua-platform` on every top-level
  navigation, and a Barracuda signature scores their absence as "not a browser". The base
  header set now carries the client hints that match a Chrome 131 on Windows, so the WAF's
  "looks like a tab" check passes.

## 2026.12.16.5

- 🧱 **Dodge the Barracuda WAF's request-signature block.** The debug body logged by `.4`
  revealed what the portal's WAF had been doing all along: it was answering the login POST
  with its own "The specified URL cannot be found" page (status 404, hidden by design — the
  WAF prefers to look like a missing route than to announce itself). Chrome sends two
  signals the WAF scores a request on: the absence of `zstd` in `Accept-Encoding`, and an
  `Upgrade-Insecure-Requests: 1` header on every top-level navigation (an HTML form submit
  counts). The request layer now matches both, and the login POST additionally carries the
  `Cache-Control: max-age=0` Chrome sends on a form submission, so the WAF's rule stops
  firing and the POST reaches the real login endpoint.
- 🕵️ **Name the firewall when a block page comes back.** On an HTTP 404 that carries the
  Barracuda markers the client now raises a plain "blocked by the portal's web application
  firewall" error, so the HA notification points at the real cause instead of an imaginary
  routing problem.

## 2026.12.16.4

- 🔬 **Log the response body on error.** The WAF-fronted portal keeps refusing the login POST
  with `404 Not Found` even once the request carries the full set of headers a Chrome form
  submit sends (`Referer`, `Origin`, `Sec-Fetch-*`). The debug log now includes the first
  500 characters of any `HTTP ≥ 400` response body, so an ASP.NET error page, a Barracuda
  block page or a "session lost" message that would otherwise stay hidden shows up at the
  log and makes the next fix pointable.

## 2026.12.16.3

- 🛂 **Browser-like `Referer` and `Origin` on the login POST.** The debug log from `.2` showed
  that the cookie-check sequence completes cleanly — the session cookies arrive, the login
  form loads at `…/default.aspx?TestingCookie=1` with HTTP 200 — but the submission then
  answers `404 Not Found` whether the client sends the credentials to the parametrised URL
  or to the stripped one. A Barracuda WAF in front of the portal treats a POST without a
  matching `Referer` and `Origin` as a cross-site request and rejects it. The client now
  attaches both headers (plus the `Sec-Fetch-*` names a Chrome form submit carries) and
  posts to the exact URL the rendered form action points at.
- 🗑️ **Retry-on-404 to the application root removed.** That retry (added in `2026.12.16`)
  only kept producing a second redirect chain that served a fresh login form, which then
  surfaced as a misleading "wrong user name or password" error. With the `Referer` fix in
  place the first POST already reaches the real login endpoint.

## 2026.12.16.2

- 🍪 **Private cookie store for the sign-in chain.** The shared Home Assistant cookie jar can
  drop a cookie between redirects when its `Set-Cookie` attributes do not meet the jar's
  stricter validation rules — on a Barracuda-fronted portal the server then loops on the
  same cookie-check URL because the cookie it just set never comes back. The WebComm client
  now keeps its own cookie dict: every `Set-Cookie` the portal returns lands in there and
  is sent back on the next request, so the cookie-check sequence completes even when the
  shared jar would otherwise lose a value along the way.
- 🪜 **Hand-rolled redirect follow with per-hop debug logs.** The request layer no longer
  relies on aiohttp's own redirect follower, so the debug log now lists every hop with its
  URL, status, `Set-Cookie` names, `Location` and the names of the cookies currently in the
  store. A redirect that would point at the same URL again is detected straight away
  instead of filling the retry cap.

## 2026.12.16.1

- 🔁 **Let the server run the cookie-check sequence on its own.** The `2026.12.14.4` preseed
  planted `AspxAutoDetectCookieSupport=1` and `testcookie=1` into the shared jar before the
  first GET, on the assumption that a fronting WAF would accept them as "already seen". A
  Barracuda-fronted portal refuses any value it did not encrypt itself (no matching `BNES_*`
  companion) and bounces the client back onto the same cookie-check redirect, which traps
  the server in a one-URL redirect loop — both for the normal start URL and for the
  `/default.aspx` fallback. Dropping the preseed lets the WAF open a clean session and the
  server completes its cookie check as it would for a real browser.
- 🧭 **Raise the redirect cap to 30.** A fronted login can legitimately take more than
  aiohttp's default ten hops — the cookie-check redirect, the WAF's own session handshake
  and ASP.NET's post-login navigation stack up — so the request layer now accepts enough
  hops for every portal seen so far to finish signing in.

## 2026.12.16

- 🎯 **Retry the login POST on the application root when the leaf URL returns 404.** When the
  bare-`/default.aspx` fallback (added in `2026.12.14.5`) serves the login form, the rendered
  form action is empty — so the POST lands on the same bare URL, which some WAF-fronted
  deployments only accept inside the cookie-check redirect chain and otherwise answer with
  `404 Not Found`. The client now retries the submission once against the portal root
  (`…/WebComm/`), which is where the browser would have come from, so the server sees it as
  a normal post-redirect login.
- 🔎 **Log the login POST target.** The debug log now names the URL the client is about to
  post to and the form's rendered `action`, which makes it easy to tell at a glance whether
  the leaf URL or the cookie-check query is responsible for a login-time 404.

## 2026.12.14.6

- 🧹 **Login POST no longer inherits the cookie-check query.** The `.3` release stripped the
  parametrised URL from the submission only when the rendered form carried no `action`, but
  on some WAF-fronted portals the server renders the form's `action` with the cookie-check
  parameters (`TestingCookie=1`, `AspxAutoDetectCookieSupport=1`) still attached, which the
  previous build then preserved through `urljoin`. The client now removes those two
  parameters from the final POST URL no matter whether they came from the page URL or the
  form's `action`, so the credentials always land on the real login endpoint.

## 2026.12.14.5

- 🪢 **Escape the cookie-check redirect loop.** On a web-firewall-fronted portal the login
  page can keep bouncing between the same cookie-check URL even once the jar holds every
  cookie the server set along the way — aiohttp hits its redirect cap and the server
  eventually answers `404 Not Found` on the parametrised URL. The first response has already
  put the firewall's session-affinity cookies in the jar, so the client now falls back to a
  single request against the bare `/default.aspx` which serves the login form directly.

## 2026.12.14.4

- 🍪 **Skip the ASP.NET cookie-check redirect on fronted portals.** When a web application
  firewall sits in front of a PERDIS portal, the `AspxAutoDetectCookieSupport` cookie the
  server sets in its first redirect sometimes does not make it back on the follow-up request —
  the firewall seems to decide the client is not a browser and strips it, and the login then
  loops on the cookie-check URL. The client now plants the two cookies a signed-in browser
  carries anyway (`AspxAutoDetectCookieSupport=1`, `testcookie=1`) into its jar before the
  first request, so the server sees them straight away and renders the login page without the
  redirect chain.

## 2026.12.14.3

- 🔑 **Login POST on a web-firewall-fronted portal no longer returns 404.** ASP.NET redirects
  the first page view to `…/default.aspx?TestingCookie=1` to check that cookies work, but the
  login form itself is meant to POST back to `…/default.aspx` — a WAF-fronted deployment
  answers the parametrised URL with `404 Not Found`. When the HTML form has no explicit
  `action`, the client now strips the cookie-check query from the page URL before posting, so
  the submission lands on the real page.

## 2026.12.14.2

- 🪪 **Browser-like request headers for fronted portals.** A web application firewall (Barracuda
  and similar) in front of a PERDIS portal can strip session cookies from clients whose
  User-Agent gives away a bot, which lands the cookie-check redirect in a loop and stalls the
  roster update. The WebComm client now presents a common browser User-Agent and matching
  `Accept` and `Accept-Language` headers, so the firewall treats the integration like a tab
  and the cookie sequence finishes as it does for a real browser.
- 🧵 **Terser redirect-loop warning.** A redirect loop no longer dumps every intermediate
  response into the log — the warning names the method, the URL and the one target the server
  keeps pointing at.

## 2026.12.14.1

- 🔑 **Login no longer fails with stale cookies.** Portals fronted by a web application firewall
  (Barracuda and friends) issue their own session cookies next to the ASP.NET `WebComm-SID`.
  When one of those outlives the server session, the login POST comes back as `404 Not Found`,
  and the next refresh — carrying the dead cookies — gets the login page back and the
  integration reads that as a wrong password. The client now clears the portal's cookies on
  every sign-in, so the server's cookie-check sequence (`AspxAutoDetectCookieSupport`,
  `TestingCookie`) runs fresh and the submitted form matches the session it just opened.

## 2026.12.14

- 🩺 **Clearer connection errors.** When the portal closes the TCP connection before answering,
  the fallback warning no longer reads `HTTP 0` but names the actual aiohttp exception (for
  example `ServerDisconnectedError`), so a transient disconnect, a TLS reset and a read timeout
  are told apart in the log without flipping the integration to debug.
- 🧪 Internal: the real-Home-Assistant test for the change action no longer leaves the script
  helper's shutdown watcher behind, which keeps the Compatibility matrix green on every
  pytest-homeassistant-custom-component version.

## 2026.12.03

- 🧱 **One source of truth for the portal specs.** The HTML fixtures the parsers test against now
  live only in the companion repository [`perdis-protocol`](https://github.com/seb5594/perdis-protocol),
  vendored here as a git submodule under `perdis-protocol/`. The duplicated copy under
  `.github/tests/fixtures/` is gone; both test suites read straight from the submodule. Clone with
  `git clone --recurse-submodules …`, or run `git submodule update --init` in an existing clone.
  CI jobs check the submodule out on every run. The submodule folder sits outside the component
  folder, so it never lands in the HACS release zip.

## 2026.11.26.10

- 🔒 The diagnostics download no longer contains the **partner of a duty swap** (a colleague's
  name), neither as its own field nor inside the details. Found in the HACS review.
- 🛡️ The `accent` option of the cards is turned into a colour before it is used: the editor's
  `[r, g, b]` list becomes `rgb(r, g, b)` (it had no effect before), a hex colour, a colour name,
  an `rgb()`/`hsl()` function or a theme variable pass, and anything else is ignored, so a stray
  quote can no longer break out of the markup.

## 2026.11.26.9

- 🚌 Nine more portals in the list: Stadtwerke Bielefeld, Stadtwerke Hamm, Stadtwerke Münster,
  Ruhrbahn, WVV Würzburg, ICB In der City Bus (Frankfurt), NVG, RET Rotterdam and Tower Transit
  Singapore. The first six answer with the PERDIS login page; WVV, Ruhrbahn and NVG were handed over
  and could not be opened from here, which the README says.
- 📖 The German disclaimer reads "Wichtig" instead of "Important".

## 2026.11.26.8

- 🧩 **Optional extras** that need a card from HACS — a time account trend (mini-graph-card) and
  the calendar as a list (Calendar Card Pro). Both are **off by default**. The card editor
  checks in the browser whether the card is installed: if not, the switch stays disabled and says
  what is missing; if it is installed later, the editor catches up by itself. An enabled extra whose
  card is missing shows a small note instead of an error. The README now says plainly that nothing
  from HACS is needed for the rest.
- 📈 New diagnostic sensor **Overtime balance (hours)**: the overtime as a plain number, for graphs
  and automations.
- 📱 The header of the all-in-one card is built for the phone first: its two actions are a symbol
  over a word — **PERDIS** (with the "open in app" symbol, so it cannot be mistaken for a link icon)
  and **Refresh** — and it wraps on very narrow screens instead of squeezing the text. Checked at
  320, 360 and 390 pixels.
- 📖 The README is rewritten in plain words: what this is, a five-step quick start, the complete
  setup with tips, a "phone first" section, the optional extras and a clear disclaimer that this
  project has nothing to do with PERDIS or INIT. New preview images with made-up data.
- 🧪 The cards now have tests of their own (`.github/tests/cards.test.cjs`).

## 2026.11.26.7

- 🔠 **PERDIS** is written in capitals everywhere (name, texts, logo, README), and the card header
  shows the way the portal is reached right next to it: **PERDIS WebComm** or **PERDIS AppComm**.
  So does the title of the sign-in step.
- 🧱 The next-shift tiles in a new order — wake-up and leave-home, shift length and breaks, pay and
  rest — with every duration one unit per line ("8 Stunden" over "41 Minuten"). The pay tile adds
  the same time once more in minutes, and the rest tile cheers a long rest. The paid time is read
  from the exact minutes, not from rounded hours.
- 😀 Emojis on the cards where they say something: the tiles, the shift type, the countdown, the
  place, the kind of day in the roster and the accounts.
- 🔗 The all-in-one card can have an **open** button next to the refresh button: it opens your
  portal by default, or the address or app (`app://package.name` on Android) in `open_url`.

## 2026.11.26.6

- 🔄 The **all-in-one card** has the refresh built in: a round button in its header asks the portal
  right now, spins while it works and shows a check mark when the roster is fresh; under the
  account it says how long ago the roster was fetched ("Aktualisiert vor 5 Minuten"). The button
  entity is now called "Refresh roster" / "Dienstplan aktualisieren".
- 🏷️ The device page shows the **version that is running**. After an update through HACS Home
  Assistant has to be restarted; until then it still runs (and serves the cards of) the old
  version, which is easy to miss — now it is visible.
- 🌍 The German name is **"Perdis Dienstplan"**. New **Dutch** translation of the setup dialog and
  the entity names ("Dienstrooster van Perdis"); the cards and the notification texts are still
  German and English only.

## 2026.11.26.5

- 🌍 The integration's display name follows the server language: **"Perdis-Dienstplan"** on a German
  Home Assistant, "Perdis Duty Roster" everywhere else (English is the fallback for any language
  without its own name).

## 2026.11.26.4

- 🧩 The **all-in-one card** shows your operator in its header: a name badge, or your own logo with
  the new `logo` option (e.g. `/local/logo.png`). The next-shift page has an even grid of six
  centered tiles; wake-up and leave-home times read "07:25 Uhr", the paid hours drop their
  redundant unit, and two new tiles show the shift length and the total breaks.
- 🕑 Durations read in their largest units with the right singular and plural — "10 Tage 15 Stunden
  48 Minuten", "1 Stunde", "in 2 Tagen" — on the cards and on the **rest before the next shift**
  sensor. The day unit of the sensors follows the number ("1 Tag", "2 Tage").
- 🔔 The notification action is explained where you build it: enter `{{ title }}` and
  `{{ message }}` to pass on exactly what Home Assistant's own notification shows, e.g. to WhatsApp.
  A service saved with the older form is carried over as an action instead of being dropped.
- 🔘 New **Refresh now** button (under *Controls* on the device page) next to the existing action.
- 🏆 New diagnostic sensors: **Roster records** (longest shift, earliest start, latest end — an idea
  from the community integration) and **Shifts with details**. More secondary sensors moved to the
  device's *Diagnostic* section: the roster and change lists, the days until the next day off and the
  weekend-points difference.
- 📅 The calendar description no longer has a blank line before the legs.
- 🔤 ÜSTRA is written in capitals and sorted under U in the setup list.

## 2026.11.26.3

- ⏸️ Back-to-back breaks in a shift are merged into one block (three short breaks become a single
  "Pause 45 Min."), in the shift-detail table and the calendar alike.

## 2026.11.26.2

- Add the Marketplace calendar category and supply the setup example URL through a translation placeholder.


## 2026.11.26.1

- 💅 The shift-detail table is now centered (header and cells), and a relief marker is spaced out
  for legibility: "+/+" reads as "+ / +".

## 2026.11.26

- 🧭 The shift detail now always shows each leg's **destination**, not only its start — "HB → Hbf" —
  even when both are the same relief point, so the end point is never missing.
- 📅 The calendar can split a shift into **one event per leg** (default on), for a structured day;
  turn it off in the options to keep a single event with the legs in the text.
- 🔔 Roster-change messages are shorter and clearer: the title is **"<account>: Dienstplanänderung"**
  and each change reads **"Freitag, 27.11. SF Neu"** with the times on the next line.
- 🛠️ The notification can now be a **full Home Assistant action** built in the options UI (pick a
  service and fill its fields, or build a sequence); `{{ title }}`, `{{ message }}`, `{{ changes }}`
  and `{{ person }}` are available. The old single-service field still works.
- 🕑 The **overtime** sensor reads the portal's way, hours:minutes ("-10:17"); **rest before the next
  shift** reads as days, hours and minutes; **remaining vacation** drops a pointless ".0".
- 🏷️ The **next shift** sensor shows a readable name ("Dienst") instead of the raw "work" when the
  portal gives no duty number. German servers see "Std."/"Tage" instead of "h"/"d".
- 🩹 The **Today** button in the shift browser sits at the top, centered, and is clearly visible; a
  few secondary sensors moved to the device's diagnostics.

## 2026.11.25.14

- 👆 Tapping the **next shift** (its own card and the all-in-one card's shift tab) now opens the same
  full breakdown pop-up as a roster day.
- 🧭 The shift detail now shows each leg's **destination**, not only its start — "HB → Hbf" — so the
  final arrival point is no longer missing.
- 🩹 An absence that the portal keeps planned times on (a sick day) now reads as **"Krank"** in the
  roster, never its duty code "k", matching the calendar.
- 🔀 The all-in-one card's editor lets you **switch tabs on and off and reorder them** with arrows.

## 2026.11.25.13

- 🧩 New **all-in-one card** (`PERDIS · All-in-one`): one mobile-first card with a tab bar that
  switches between your next shift, the roster, your accounts and the calendar — like the app. Pick
  which tabs to show in the editor. It reuses the standalone cards, so everything (the tap pop-up,
  the shift browser, the calendar) works inside it too. The individual cards stay available.

## 2026.11.25.12

- 👆 Tapping a day in the roster list now opens a **pop-up with that day's full shift breakdown** —
  the reporting point, lines and every leg as a table — instead of the bare duty-number entity. A
  day off shows as such. A custom tap action, if you set one, still takes over.
- 🏷️ Clearer card names in the picker (**PERDIS · …**), so the cards are easy to find and tell apart.

## 2026.11.25.11

- 🩹 Recover a shift the portal drops from its month overview. WebComm now and then renders one day
  without its cell, so a shift — tomorrow's, typically — went missing from the roster and the
  calendar entirely. Each upcoming day is now opened the way clicking it in the browser does
  (`roster.aspx?<day>` then `shift.aspx?<day>`), which lists the day again and fills in its real
  times, so it no longer vanishes.

## 2026.11.25.10

- 🗓️ New **Perdis: calendar** card draws a month calendar of your roster and finds your calendar
  entity on its own — nothing to type, just like the other cards. The calendar entity now carries
  its role, so the card picks it up automatically.

## 2026.11.25.9

- 🩹 Fix a day going missing from a calendar roster: the day next to the selected one is often
  rendered without its own date link, which dropped it entirely (so tomorrow's shift could vanish).
  Such a day is now dated from its neighbours and kept.

## 2026.11.25.8

- 🔵 The shift browser gained a **Today** button that jumps straight back to today (or the next
  shift) after paging around.
- 🗓️ A day the portal lists only with a note ("no information for this day yet") stays on the
  calendar, so today is never missing from it; only an empty parser artefact is left out.

## 2026.11.25.7

- ◀▶ The **shift-detail card is now a browser**: arrows page through the coming days, each shift
  shown with its place, times and full leg table, a day off as such. The roster sensor carries each
  day's legs so the card can leaf through them.

## 2026.11.25.6

- 🧩 The dashboard cards size to their content in the new **sections** dashboard layout, so the fact
  tiles of the shift card and long tables/lists are no longer clipped at the bottom.

## 2026.11.25.5

- 🗒️ The roster card drops the code from an absence, like the calendar does: **Krank** and **Frei**
  instead of "Krank (k)" and "Frei (R)", while a real shift keeps its number and an unknown entry
  keeps its own code.

## 2026.11.25.4

- 💼 The accounts card is tidier: a tile the portal does not provide (weekend points on a portal
  without them) is **hidden** instead of showing an empty "–", it gained a **Time account today**
  tile in hours:minutes, and the monthly planned-hours tile works again.
- 🗒️ The roster card shows an unrecognised entry by its own code (e.g. **SF Neu**) rather than
  "Unknown (SF Neu)", matching the calendar.

## 2026.11.25.3

- 🗓️ Next month's shifts are detailed on a **navigation-based portal**: the roster is opened on a
  shift's own day (roster.aspx?YYYY-MM-DD) before its detail page is read, exactly as clicking
  "next" in the browser does — so the shifts of the following month get their legs, not only the
  current month. Covered by a regression test against a portal that mimics this behaviour.

## 2026.11.25.2

- ⏱️ Time accounts now read in the portal's own **hours:minutes** form: the accounts card shows the
  overtime as **−10:17**, not the confusing decimal **−10.3 h**. The exact value is also on the
  overtime and time-account sensors as a `balance` attribute.
- 🗓️ An unrecognised roster entry now keeps its own code in the calendar (e.g. **SF Neu**) instead
  of the generic "Dienstplan", and an empty placeholder day no longer becomes an event.
- 🔎 Next month's shifts: the month is re-opened before its shifts are read, and a shift whose detail
  page carries no legs is logged, so a missing breakdown can be traced.

## 2026.11.25.1

- 🧾 New **Perdis: shift detail** dashboard card: the next shift broken into its legs as a real
  table — reporting point, time, line, course and relief direction, with the breaks called out.
  Its visual editor lets you hide the course or relief column and the breaks. The legs now also
  ride on the **next shift** sensor as a `legs` attribute, for your own templates and cards.

## 2026.11.25

- 🗓️ Next month's shifts are now detailed again: a sick day (which the roster still lists with
  times) no longer counts as a "no detail page" and no longer stops the breakdown of the shifts
  that follow it.
- 🧾 An absence now reads as just its name in the calendar: "Krank k" and "Krank (k)" both become
  plain **Krank**, and a day off is **Frei** without its code. The duty number and lines stay on
  the real shifts.
- 🔔 Friendlier roster-change messages, e.g. **"Frei eingetragen für Montag, 30.11."** instead of
  "aus unknown wurde frei", each with the full weekday and date.
- 🏷️ A known operator names the account **"&lt;short&gt; - &lt;personnel number&gt;"** (e.g.
  `VGF - 12345`); a portal added by hand keeps the personnel number and surname.
- 🧰 Even wider Home Assistant support (verified down to **2023.8**): graceful fallbacks for the
  service responses and validation errors, the re-authentication, the device info, the frozen
  entity descriptions, the operator dropdown sorting and the coordinator's own config entry.

## 2026.11.24.5

- ⏱️ New **Time account today** sensor, read from the daily-values page ("Tageswerte"): the day's
  balance at a glance, with the planned and worked hours, the running account and the last ten days
  in its attributes. Portals that do not offer the page simply do not get the sensor.
- 🧮 Upcoming shifts are now broken down for the **whole roster ahead**, next month included — not
  only the first few days. A shift keeps its breakdown until it actually changes, so only genuinely
  new days ever cost an extra request.
- 📖 The calendar reads a shift more clearly: every leg leads with its **place and time**, then its
  **line and course**, with the relief direction in parentheses (e.g. `Hbf 10:32–14:32 · Line 21 ·
  Course 11 (+/-)`). Breaks are shown as breaks, and the old summary line at the top is gone.
- 🧰 Runs on **much older Home Assistant versions** (down to 2024.3): the time-zone lookup, the
  options section, the card path, the coordinator setup and the re-authentication all fall back
  gracefully on cores that predate the newer APIs.
- 🃏 The readme now explains what to do when the **dashboard cards do not appear** in the card
  picker — almost always a cached frontend that a reload clears.

## 2026.11.24.4

- 🔀 Each shift leg now shows its **relief direction** (the `+/-` marker from the detail page), so a
  driver sees where they take a vehicle over and where they hand it off.
- 👀 Duty swaps are **read-only** for now: the **Open duty swaps** sensor and the **Perdis: duty
  swaps** card list the open offers and the request window. Entering and answering swaps from Home
  Assistant will follow once it is fully tested against a live portal.

## 2026.11.24.3

- 🔄 **Duty swaps** on portals that offer them: a new **Open duty swaps** sensor lists the open
  offers and the period new requests may cover, and a new **Perdis: duty swaps** Lovelace card
  shows them with one-tap **Accept**, **Reject** and **Withdraw**, plus a small form to **request**
  a swap (with a **Check** that only validates it first).
- 🛠️ New services `perdis_roster.swap_request`, `swap_accept`, `swap_reject` and `swap_withdraw`
  for automations and scripts. Every swap is only ever submitted when you trigger it; nothing is
  sent to the portal on its own. Portals without a swap page simply do not get the sensor or card.

## 2026.11.24.2

- 🗓️ The month calendar is read more completely: each day's date comes from its own link, the shift
  times, reporting point and paid hours come straight from the day's tooltip, and the faded days of
  the neighbouring months are ignored. Absence codes (free day, vacation, sick) are recognised.
- 🏖️ Remaining vacation is read from the leave page's summary ("Restanspruch"), including the
  layout that lists several leave accounts side by side in one row.

## 2026.11.24.1

- 🏷️ The account is now named "&lt;personnel number&gt; - &lt;surname&gt;" (e.g. `12345 - Mustermann`),
  read from the login and the portal header, in whichever order the header writes the name.
- 🗂️ The portal pages are matched to the standard WebComm filenames and more menu labels
  (`Summen`, `Tageswerte`, `Urlaubswunsch` …), so page discovery works on more portals.
- ⏱️ The time-account balance is also read when the accounts page lists it as a
  "Konto / Von / Bis / Wert" table with the value in the last column.

## 2026.11.24

- 🧩 The calendar now always shows the leg-by-leg breakdown of a shift (preparation, driving legs
  with their line, breaks), not only its start and end. The detail page is read for every working
  day in the window that still lacks the breakdown, even on portals whose month roster already
  shows the times. Portals that serve no detail page are detected and left alone.

## 2026.11.23.5

- 🕐 Exact shift times, reporting points, lines and a leg-by-leg breakdown are now read from each
  shift's own detail page, not only the duty number from the month roster. The calendar shows the
  real start and end and the legs; a new "Fetch exact shift times for this many days ahead" option
  (default 10, 0 = off) bounds how many detail pages are fetched.
- 🗓️ The month roster is read even when a day cell shows only a code (no tooltip), and the month is
  taken from the page heading so number-only calendars are dated correctly.
- 🔔 Notifications: assign the employee as a **person** entity and set a **notification service**
  (e.g. `notify.mobile_app_phone`) or any `domain.service`/script to call on roster changes. The
  `perdis_roster_event` already lets automations run any custom action.

## 2026.11.23.4

- 🏷️ The account is now named "<transit company> - <employee name>" (read from the portal header),
  instead of the personnel number; it falls back to the number when the portal shows no name.

## 2026.11.23.3

- 🚌 Added the VGF Frankfurt and üstra Hannover WebComm portals to the operator list, both verified.
- 🔧 A manually entered address no longer needs the `/WebComm/` folder: it is appended automatically.
- 🔎 Only sensors a portal can actually fill are created. At setup the integration probes which
  pages the portal serves and which account values it returns, and leaves out the rest, so a portal
  that does not expose weekend points or time accounts no longer shows them as permanently unknown.
- 🗓️ The roster is now read from portals that render it as an ASP.NET calendar (the shift in each
  day's tooltip), not only from table layouts, and the canonical WebComm page names
  (`roster.aspx`, `balances.aspx`, `planbals.aspx`) are tried when the menu labels are not
  recognised. This fixes portals that previously returned no data at all.

## 2026.11.23.2

- 🆔 Renamed the integration domain from `perdis` to `perdis_roster` for a clearer, less
  product-bound identifier. This only affects fresh installs; there is no released version with the
  old domain to migrate from.

## 2026.11.23.1

- 🃏 The dashboard cards are now fully configurable, each with a grouped visual editor (Content,
  Appearance, Behaviour): account, title, header icon, accent colour and a full Lovelace tap
  action on every card.
  - Shift card: choose which facts (wake up, leave, paid, rest) to show, and toggle the location,
    lines, countdown and progress bar.
  - Roster card: hide day types, switch off the week grouping, the tags, the location, the lines
    or the today highlight.
  - Accounts card: pick and order the tiles (now including planned hours of the month) and set a
    fixed number of columns.
- 💅 Fresher card look: an accent-tinted hero block on the shift card, softer tiles and hover
  feedback, all theme-aware in light and dark.
- 🩹 Compatibility with Home Assistant 2026.9 and newer: the calendar entity registers again, and
  the device is looked up without the deprecated `device_registry.async_get_device`.


## 2026.11.23

First release of **Perdis Duty Roster**, an unofficial integration for the duty rosters of
MOBILE-PERDIS portals (INIT does not document their interfaces).

- 🚌 Setup with a list of transit companies whose WebComm portal was checked (BOGESTRA, DVG
  Duisburg, RegioBus Hannover, Rheinbahn, rnv, Salzburg AG, Transdev NL, WSW) or any address
  copied from the browser.
- 🔐 WebComm sign-in like a browser: ASP.NET cookie check, view state, automatic renewal of an
  expired session, a repair notice when the password changed.
- 🧭 The roster, account and weekend points pages are found in the portal menu; columns are
  recognised by their header text in German, English and Dutch; times past midnight and split
  shifts are handled; later months are read through the page's "next" button.
- 📱 Experimental AppComm (Perdis mobile) client for the JSON service behind the app, with
  configurable endpoints and a flexible reader for its answers.
- 📊 Sensors for the next shift, wake-up and leave-home time, rest before the next shift, today and
  tomorrow, the next day off, working days in a row, free weekends, planned hours, overtime,
  vacation, weekend points and the distance to the group average.
- 🔔 Roster changes are detected, kept for 14 days and reported as a notification and an event.
- ⚡ Device triggers and `perdis_event` for wake up, leave home, shift start and end, free weekend
  and roster changes, set as timers to the second.
- 🗓️ Calendar with every shift and day off.
- 🃏 Three dashboard cards (next shift, roster, accounts) that register themselves, with a visual
  editor, in German and English.
- 🛠️ Services `perdis.refresh` and `perdis.get_duties`, diagnostics without personal data.
- 💾 The last roster is cached, survives portal maintenance and is only written when it changed.
- 🪶 No extra Python packages: HTML is read with the standard library.
- 🌍 English and German translations.
