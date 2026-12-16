"""Client for the classic PERDIS WebComm portal (ASP.NET WebForms in the browser).

How a WebComm portal behaves, as seen on the public login pages of several operators:

* The application lives in a folder, usually `/WebComm/`. Opening it redirects to
  `default.aspx`, first with `AspxAutoDetectCookieSupport=1` and then with `TestingCookie=1`:
  ASP.NET checks that the client keeps cookies. The session cookie is `WebComm-SID`.
* The login is an ASP.NET login control (`...$lgnLogin$UserName`, `...$Password`,
  `...$LoginButton`) inside the one page form, guarded by `__VIEWSTATE` and `__EVENTVALIDATION`.
* After the login `default.aspx` shows the menu. Its entries differ per operator and language,
  so the client finds the roster and the account pages by the words in their links.

Nothing of this is documented by INIT; the client therefore reads pages like a browser would and
never relies on fixed element ids.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from http.cookies import SimpleCookie
import logging
from urllib.parse import urljoin, urlsplit

import aiohttp

from ..models import Duty, DutyType, Snapshot
from ..parsing.dutyswap import parse_duty_swaps, parse_swap_window
from ..parsing.html import Element, PostBack, links, login_form, parse_forms, parse_html
from ..parsing.values import normalize_label
from ..parsing.shift_detail import ShiftDetail, parse_shift_detail
from ..parsing.webcomm import WebCommPages, WebCommParser
from .base import (
    REQUEST_TIMEOUT,
    PerdisAuthError,
    PerdisConnectionError,
    PerdisPortalError,
    PortalClient,
)

_LOGGER = logging.getLogger(__name__)

MAX_ROSTER_PAGES = 4  # the current period plus up to three "next" pages (months or weeks)

# A browser-like header set so web-application firewalls (Barracuda and friends) in front of a
# PERDIS portal let the request through.
#
# Barracuda WAFs score each request against a signature list and block anything that does not
# look like a real browser; they answer the block with HTTP 404 and a page saying "The specified
# URL cannot be found", so a mismatch surfaces as a plain not-found error. The headers below
# match what Chrome sends on an HTML form submission, with the two gotchas removed that trip
# older Barracuda rule sets:
#
# * ``Accept-Encoding`` leaves out ``zstd`` — Chrome 123+ advertises it but older Barracuda
#   signatures classify any request that carries it as "unknown client".
# * ``Upgrade-Insecure-Requests: 1`` is present — Chrome always sends it on a top-level
#   navigation (an HTML form submit counts), and its absence is one of the signals the WAF
#   uses to tell a bot apart from a tab.
BROWSER_HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Upgrade-Insecure-Requests": "1",
    # Client-hint headers Chrome sends on every top-level navigation. Barracuda signatures
    # score the absence of the ``sec-ch-ua`` trio as "not a browser", which is enough to
    # trigger a block even when every other Chrome signal matches.
    "sec-ch-ua": '"Chromium";v="131", "Google Chrome";v="131", "Not_A Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
}

# Fingerprints of the Barracuda WAF's default "request blocked" response. The WAF answers with
# HTTP 404 and this page whenever one of its signature rules fires; raising a clear error here
# saves the user from chasing an imaginary routing problem.
BARRACUDA_BLOCK_MARKERS = (
    "The specified URL cannot be found",
    "border: 3px solid #4991C5",
)

# Words in menu links, per page kind, in German, English and Dutch.
PAGE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "roster": (
        "dienstplan", "monatsplan", "mein plan", "meine dienste", "diensteinteilung",
        "dienstübersicht", "einsatzplan", "fahrplan", "duty", "roster", "schedule",
        "rooster", "dienstrooster", "planung",
    ),
    "balances": (
        "salden", "saldo", "konten", "konto", "zeitkonten", "stundenkonto", "summen",
        "balances", "accounts", "tegoeden", "saldi", "totals",
    ),
    "daily_values": (
        "tageswerte", "tageskonto", "tagesbilanz", "tagessalden", "tagesübersicht",
        "daily", "daily values", "dagwaarden", "dagoverzicht",
    ),
    "vacation": (
        "urlaub", "resturlaub", "urlaubskonto", "plansalden", "leave", "vacation", "verlof",
    ),
    "weekend_points": (
        "we-punkte", "we punkte", "wochenendpunkte", "wochenende", "punkte",
        "weekend points", "weekendpunten",
    ),
    "dutyswap": (
        "dienst tauschen", "diensttausch", "tauschen", "tausch", "swap", "duty swap",
        "shift swap", "dienstruil", "ruilen",
    ),
}
# Filenames WebComm uses regardless of the portal's menu language. They are tried when the menu
# did not reveal a page of that kind, so a portal whose menu labels we do not recognise still works.
CANONICAL_PAGES: dict[str, str] = {
    "roster": "roster.aspx",
    "balances": "balances.aspx",
    "daily_values": "dailybal.aspx",
    "vacation": "holidays.aspx",
    "weekend_points": "wepunkte.aspx",
    "dutyswap": "dutyswap.aspx",
}
# The roster page accepts the month as a query string, e.g. roster.aspx?2026-11-01.
CANONICAL_ROSTER = "roster.aspx"
# Each shift's detail page (its legs with real times) answers at shift.aspx?YYYY-MM-DD.
CANONICAL_SHIFT = "shift.aspx"
MAX_DETAIL_FETCHES = 16  # a hard ceiling on detail pages fetched per refresh
# When the month roster already carries the times but a working day's detail page serves no leg
# table, the portal simply has no per-shift breakdown: stop probing after this many such misses so
# we do not fetch a detail page for every working day on every refresh.
MAX_DETAIL_MISSES = 2
NEXT_PERIOD_SYMBOLS = (">", ">>", "»", "›", "→")
NEXT_PERIOD_WORDS = ("vor", "weiter", "nächste", "naechste", "next", "volgende", "später")
NEXT_PERIOD_TARGETS = ("next", "vor", "weiter", "nextmonth", "btnnext")
ERROR_ELEMENT_IDS = ("errorMessage", "FailureText", "lblError", "lblMessage", "meldung")
LOCKED_WORDS = ("gesperrt", "locked", "geblokkeerd", "blocked")


@dataclass(slots=True)
class _Page:
    url: str
    html: str
    document: Element

    @property
    def asks_for_password(self) -> bool:
        return login_form(self.document) is not None


class WebCommClient(PortalClient):
    """Signs in to WebComm, finds the pages of interest and reads them."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        base_url: str,
        username: str,
        password: str,
        zone,
        page_overrides: dict[str, str] | None = None,
        detail_days: int = 0,
    ) -> None:
        super().__init__(session, base_url, username, password)
        self._zone = zone
        self._parser = WebCommParser(zone)
        self._overrides = {kind: path for kind, path in (page_overrides or {}).items() if path}
        self._detail_days = detail_days
        self._pages: dict[str, str] = {}
        self._menu_html = ""
        self._signed_in = False
        self._lock = asyncio.Lock()
        # A private cookie store that survives the shared Home Assistant jar's quirks: some
        # `Set-Cookie` values a fronting firewall emits (no `Path`, no `Domain`, different
        # casing) are dropped by aiohttp's safe cookie jar, and the server then loops on its
        # cookie-check redirect because the cookie it just set never comes back. Every
        # `Set-Cookie` the portal returns lands in here and is sent back on the next request.
        self._portal_cookies: dict[str, str] = {}

    @property
    def discovered_pages(self) -> dict[str, str]:
        return dict(self._pages)

    # --- Sign-in -----------------------------------------------------------------------------

    async def async_login(self) -> None:
        # Clear any stale session cookies from a previous sign-in so the server's cookie-check
        # sequence (`AspxAutoDetectCookieSupport`, `TestingCookie`) runs from scratch and the
        # submitted form matches the session the server just opened. Do NOT preseed those
        # cookies ourselves: on Barracuda-fronted portals the WAF rejects any value it did not
        # encrypt itself (no matching `BNES_*` companion) and bounces the client back onto the
        # same cookie-check redirect, which traps the server in a one-URL redirect loop.
        self._clear_portal_cookies()
        try:
            start = await self._get(self.base_url)
        except PerdisConnectionError as error:
            # When the first GET did not escape the cookie-check redirect — either because
            # aiohttp hit its redirect cap on a legitimately long chain or because the server
            # kept bouncing on the same URL — try the bare login page directly. The earlier
            # redirects have already seeded the WAF's `BNES_*` session cookies into the jar.
            message = str(error)
            if ("looped on" not in message and "redirected to itself" not in message
                    and "status=404" not in message):
                raise
            _LOGGER.debug("Cookie-check redirect would not settle (%s); trying bare /default.aspx",
                          error)
            parts = urlsplit(self.base_url)
            bare = f"{parts.scheme}://{parts.netloc}{parts.path}default.aspx"
            start = await self._get(bare)
        if not start.asks_for_password:  # still signed in from an earlier session
            self._remember_menu(start)
            return
        form = login_form(start.document)
        if not form or not form.username_field:
            raise PerdisPortalError("The portal shows no login form with a user name field")
        fields = dict(form.fields)
        fields[form.username_field] = self._username
        fields[form.password_field] = self._password
        if form.submit:
            fields[form.submit[0]] = form.submit[1]
        # Post to the exact URL the rendered form action points at — ASP.NET's login handler
        # only picks up the credentials when the cookie-check query (`TestingCookie=1`) is still
        # present. The hidden `__VIEWSTATE` and `__EVENTVALIDATION` already carry the server's
        # session state. Also attach the `Referer` and `Origin` headers a real browser would
        # send on the form submission: a Barracuda WAF in front of the portal treats the POST
        # as a cross-site request without them and answers 404 on the parametrised URL.
        post_url = urljoin(start.url, form.action) if form.action else start.url
        origin = f"{urlsplit(start.url).scheme}://{urlsplit(start.url).netloc}"
        post_headers = {
            "Referer": start.url,
            "Origin": origin,
            # These Sec-Fetch-* names make the request match a Chrome form submit; Barracuda's
            # bot-detection ruleset gates POSTs on them.
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-User": "?1",
            "Sec-Fetch-Dest": "document",
            # Chrome sends these on every form POST; a Barracuda rule scores their absence.
            "Cache-Control": "max-age=0",
        }
        _LOGGER.debug("Login POST to %s (form action=%r, start url=%s)",
                      post_url, form.action, start.url)
        answer = await self._post(post_url, fields, headers=post_headers)
        if answer.asks_for_password:
            message = _error_text(answer.document)
            if any(word in message.lower() for word in LOCKED_WORDS):
                raise PerdisAuthError(f"The portal locked the account: {message}")
            raise PerdisAuthError(message or "The portal did not accept the user name or password")
        self._remember_menu(answer)
        _LOGGER.debug("Signed in to %s, menu pages: %s", self.base_url, self._pages)

    def _clear_portal_cookies(self) -> None:
        """Drop every portal cookie from both stores so the next sign-in starts from scratch."""
        self._portal_cookies.clear()
        jar = self._session.cookie_jar
        host = urlsplit(self.base_url).hostname
        if host and hasattr(jar, "clear_domain"):
            jar.clear_domain(host)

    def _remember_menu(self, page: _Page) -> None:
        self._signed_in = True
        self._menu_html = page.html
        self._pages = self._find_pages(page)
        self._employee_name = self._parser.parse_employee_name(page.html) or self._employee_name

    def _find_pages(self, menu: _Page) -> dict[str, str]:
        """Kind -> absolute URL, from the options, then the menu links, then canonical filenames."""
        found = {kind: urljoin(self.base_url, path) for kind, path in self._overrides.items()}
        for text, href in links(menu.document):
            label = normalize_label(text)
            for kind, keywords in PAGE_KEYWORDS.items():
                if kind not in found and any(keyword in label for keyword in keywords):
                    found[kind] = urljoin(menu.url, href)
                    break
        # Fill the kinds the menu did not reveal with the filenames WebComm uses everywhere, so a
        # portal whose menu labels we do not recognise still gets probed. A canonical page that does
        # not exist simply answers 404 and is dropped when it is fetched.
        for kind, filename in CANONICAL_PAGES.items():
            found.setdefault(kind, urljoin(self.base_url, filename))
        return found

    # --- Reading -----------------------------------------------------------------------------

    async def async_fetch(self, start: date, end: date, now: datetime,
                          known: dict[date, Duty] | None = None) -> Snapshot:
        async with self._lock:  # one portal session, one request sequence at a time
            if not self._signed_in:
                await self.async_login()
            self._reachable = set()
            pages = WebCommPages(menu=self._menu_html)
            try:
                roster = await self._roster_pages(self._pages["roster"], start, end, now.date())
            except (KeyError, PerdisConnectionError, PerdisPortalError) as error:
                _LOGGER.warning("PERDIS roster page unavailable for %s (%s); set it in the options",
                                self.base_url, error)
            else:
                pages.roster = roster
                self._reachable.add("roster")
            for kind in ("balances", "daily_values", "vacation", "weekend_points"):
                if kind not in self._pages:
                    continue
                try:
                    page = await self._get_signed_in(self._pages[kind])
                except (PerdisConnectionError, PerdisPortalError) as error:  # optional pages
                    _LOGGER.debug("Optional page %s unavailable: %s", kind, error)
                    continue
                setattr(pages, kind, page.html)
                self._reachable.add(kind)
            snapshot = self._parser.parse(pages, now)
            await self._enrich_with_details(snapshot, now.date(), known or {})
            await self._read_swaps(snapshot, now.date())
        return snapshot

    async def _read_swaps(self, snapshot: Snapshot, today: date) -> None:
        """Read the open shift swaps and the period the portal accepts swap requests for."""
        url = self._pages.get("dutyswap")
        if not url:
            return
        try:
            page = await self._get_signed_in(url)
        except (PerdisConnectionError, PerdisPortalError) as error:  # the portal has no swap page
            _LOGGER.debug("Duty-swap page unavailable: %s", error)
            return
        snapshot.swaps = parse_duty_swaps(page.html, today)
        snapshot.swap_window = parse_swap_window(page.html, today)
        self._reachable.add("dutyswap")

    async def _enrich_with_details(self, snapshot: Snapshot, today: date, known: dict[date, Duty]) -> None:
        """Fill in — and, where the month overview dropped a day, recover — every upcoming shift.

        The month roster gives at most a duty number and a start and end, and now and then it drops a
        working day from its grid altogether: ASP.NET renders the odd day without the usual link, so
        for instance tomorrow's shift can be missing from the overview entirely. Both are cured the
        same way, by doing exactly what a driver does in the browser — open the day's roster
        (``roster.aspx?YYYY-MM-DD``) and then its shift page (``shift.aspx?YYYY-MM-DD``). The
        navigated roster still lists the day the overview left out and carries its duty number, and
        the shift page adds the real reporting points, lines, courses and legs.

        Only the near-term window is walked, one day at a time. A day already broken down on an
        earlier refresh is reused without a request — so the whole window (next month included) stays
        detailed while only new or changed days cost anything, and a remembered shift keeps a day on
        the roster even once the overview drops it. A per-refresh ceiling spreads the first fill over
        a few refreshes, and days off and absences, which have no shift page, are left untouched.
        """
        if self._detail_days <= 0 or "roster" not in self._pages:
            return
        roster_url = self._pages["roster"]
        detail_url = urljoin(roster_url, CANONICAL_SHIFT)
        by_day = {duty.day: duty for duty in snapshot.duties}
        fetched = misses = 0
        active_month: date | None = None
        for current in _days(today - timedelta(days=1), today + timedelta(days=self._detail_days)):
            existing = by_day.get(current)
            # A day off or an absence (sick, vacation) has no per-leg page; a shift already broken
            # down needs nothing more. Everything else is a working day to detail — or a gap to fill.
            if existing is not None and (not existing.is_working or existing.segments):
                continue
            previous = known.get(current)
            if previous is not None and previous.segments and (existing is None or previous.code == existing.code):
                # The same shift was detailed on an earlier refresh: reuse it, no request. When the
                # overview has since dropped the day, the remembered shift keeps it on the roster.
                by_day[current] = _reuse_detail(previous, existing)
                continue
            if fetched >= MAX_DETAIL_FETCHES or misses >= MAX_DETAIL_MISSES:
                continue
            month = current.replace(day=1)
            if existing is None:
                # Missing from the overview: open the day (which also puts its month in context) and
                # read it straight from the navigated roster, number and all.
                existing = await self._roster_day(roster_url, current)
                active_month = month
            elif month != active_month:
                # The portal serves a shift's detail only once its month's roster is open.
                await self._open_roster_month(roster_url, current)
                active_month = month
            try:
                page = await self._get_signed_in(f"{detail_url}?{current.isoformat()}")
            except (PerdisConnectionError, PerdisPortalError) as error:
                _LOGGER.debug("Shift detail for %s unavailable: %s", current, error)
                continue
            fetched += 1
            detail = parse_shift_detail(page.html, current, self._zone)
            if detail.has_times:
                duty = existing if existing is not None else Duty(day=current, duty_type=DutyType.WORK)
                detail.apply_to(duty)
                by_day[current] = duty
            elif existing is not None and existing.duty_type is DutyType.WORK and existing.has_times:
                _LOGGER.debug("Shift %s on %s has no leg table on its detail page", existing.code, current)
                # A real shift with times whose detail page carries no legs: the portal offers no
                # per-shift breakdown, so stop probing it after a couple of such misses.
                misses += 1
        snapshot.duties = sorted(by_day.values(), key=lambda duty: duty.day)

    async def _open_roster_month(self, roster_url: str, day: date) -> None:
        """Open the roster on `day` (roster.aspx?YYYY-MM-DD) so that day's shift detail is served."""
        try:
            await self._get_signed_in(f"{roster_url}?{day.isoformat()}")
        except (PerdisConnectionError, PerdisPortalError) as error:
            _LOGGER.debug("Could not open the roster on %s before reading its shift: %s", day, error)

    async def _roster_day(self, roster_url: str, day: date) -> Duty | None:
        """Open ``roster.aspx?YYYY-MM-DD`` (as clicking the day does) and return that day's entry.

        This both puts the day's month in context for its shift page and reads the day from the
        navigated roster, which still lists it — number and all — when the month overview left it out.
        """
        try:
            page = await self._get_signed_in(f"{roster_url}?{day.isoformat()}")
        except (PerdisConnectionError, PerdisPortalError) as error:
            _LOGGER.debug("Could not open the roster on %s: %s", day, error)
            return None
        return next((duty for duty in self._parser.parse_roster(page.html, day) if duty.day == day), None)

    async def _roster_pages(self, url: str, start: date, end: date, today: date) -> list[str]:
        """The roster HTML for the needed months: by month query string, or by paging through it."""
        if url.lower().rstrip("/").endswith(CANONICAL_ROSTER):
            months = await self._roster_months(url, start, end)
            if months:
                return months
        return await self._roster_by_postback(url, end, today)

    async def _roster_months(self, url: str, start: date, end: date) -> list[str]:
        """Fetch roster.aspx?YYYY-MM-01 for each month between `start` and `end`."""
        pages: list[str] = []
        month = start.replace(day=1)
        last = end.replace(day=1)
        while month <= last and len(pages) <= MAX_ROSTER_PAGES:
            page = await self._get_signed_in(f"{url}?{month.isoformat()}")
            pages.append(page.html)
            month = (month + timedelta(days=32)).replace(day=1)
        return pages

    async def _roster_by_postback(self, url: str, end: date, today: date) -> list[str]:
        """The roster page and, while it ends before `end`, the periods reached by its next button."""
        page = await self._get_signed_in(url)
        collected = [page.html]
        for _ in range(MAX_ROSTER_PAGES - 1):
            last_day = max((duty.day for duty in self._parser.parse_roster(page.html, today)), default=None)
            control = _next_period_control(page.document)
            if last_day is None or last_day >= end or control is None:
                break
            page = await self._postback(page, control)
            if page.html in collected:
                break
            collected.append(page.html)
        return collected

    async def _get_signed_in(self, url: str) -> _Page:
        """GET a page; when the session has expired, sign in again once and repeat."""
        page = await self._get(url)
        if page.asks_for_password:
            _LOGGER.debug("WebComm session expired, signing in again")
            self._signed_in = False
            await self.async_login()
            page = await self._get(url)
            if page.asks_for_password:
                raise PerdisAuthError("The portal asks for the password again right after signing in")
        return page

    async def _postback(self, page: _Page, control: PostBack) -> _Page:
        """Submit the page form the way clicking `control` in the browser would."""
        form = next(iter(parse_forms(page.document)), None)
        if form is None:
            raise PerdisPortalError("The roster page has no form to change the period")
        fields = dict(form.fields)
        if control.is_button:
            fields[control.target] = control.value
            fields.setdefault("__EVENTTARGET", "")
            fields.setdefault("__EVENTARGUMENT", "")
        else:
            fields["__EVENTTARGET"] = control.target
            fields["__EVENTARGUMENT"] = control.argument
        return await self._post(urljoin(page.url, form.action or page.url), fields)

    # --- HTTP --------------------------------------------------------------------------------

    async def _get(self, url: str) -> _Page:
        return await self._request("GET", url)

    async def _post(self, url: str, fields: dict[str, str],
                    headers: dict[str, str] | None = None) -> _Page:
        return await self._request("POST", url, data=fields, headers=headers or {})

    async def _request(self, method: str, url: str, **kwargs) -> _Page:
        """Send a request and follow redirects by hand with a private cookie store.

        aiohttp's own redirect follower stores cookies in the session's shared jar and, on
        top of that, re-encodes any cookie passed through the ``cookies=`` parameter: it
        wraps values that contain reserved characters (``=``, ``/``, ``+``) in double quotes,
        which breaks the Barracuda WAF's ``BNES_*`` session cookies because they are raw
        Base64 and the quotes become part of the server-side value. On a WebComm portal in
        front of that WAF, this surfaces as an endless cookie-check redirect: the server
        sets ``AspxAutoDetectCookieSupport`` and ``BNES_AspxAutoDetectCookieSupport``,
        expects them back on the next hop, aiohttp sends quoted versions, ASP.NET does not
        recognise the ``AspxAutoDetectCookieSupport`` value, and the server loops on the
        same cookie-check URL forever.

        The request layer therefore builds the ``Cookie`` header itself from the private
        store and clears the shared jar for this host after every hop so aiohttp cannot
        inject a second, quoted copy. Each hop is logged (URL, status, Set-Cookie names,
        Location, stored cookies) so a lingering cookie problem can be pinpointed quickly.
        """
        headers = {**BROWSER_HEADERS, **kwargs.pop("headers", {})}
        # Strip options meant for aiohttp's own redirect follower; we do that work ourselves.
        kwargs.pop("max_redirects", None)
        kwargs.pop("allow_redirects", None)
        data = kwargs.pop("data", None)
        current_method = method
        current_url = url
        current_data = data
        max_hops = 30
        host = urlsplit(url).hostname
        jar = self._session.cookie_jar
        try:
            for hop in range(max_hops):
                hop_headers = self._headers_with_cookies(headers)
                async with self._session.request(
                    current_method, current_url, timeout=REQUEST_TIMEOUT,
                    headers=hop_headers, data=current_data,
                    allow_redirects=False, **kwargs,
                ) as response:
                    # Keep aiohttp from carrying its own cookies into the next hop — we
                    # own the cookie header, so the shared jar must stay empty for this host.
                    if host and hasattr(jar, "clear_domain"):
                        jar.clear_domain(host)
                    set_cookies = response.headers.getall("Set-Cookie", [])
                    for raw in set_cookies:
                        self._merge_set_cookie(raw)
                    if _LOGGER.isEnabledFor(logging.DEBUG):
                        _LOGGER.debug(
                            "Hop %d: %s %s -> %d, Set-Cookie x%d (%s), Location=%s, store=%s",
                            hop, current_method, current_url, response.status, len(set_cookies),
                            [_cookie_name(line) for line in set_cookies],
                            response.headers.get("Location"), sorted(self._portal_cookies),
                        )
                    if response.status in (301, 302, 303, 307, 308):
                        location = response.headers.get("Location")
                        if not location:
                            raise PerdisConnectionError(
                                f"{current_method} {current_url} redirected without a Location header")
                        next_url = urljoin(str(response.url), location)
                        if next_url == current_url:
                            raise PerdisConnectionError(
                                f"{current_method} {current_url} redirected to itself at hop {hop}")
                        # 303 always, 301/302 after a POST turn into a GET without the original body.
                        if response.status == 303 or (response.status in (301, 302)
                                                     and current_method == "POST"):
                            current_method = "GET"
                            current_data = None
                        current_url = next_url
                        continue
                    html = await response.text(errors="replace")
                    if response.status >= 400:
                        # Log the body so a WAF or ASP.NET error page explaining the
                        # refusal (session lost, request path, CSRF) shows up in the debug log.
                        preview = " ".join(html.split())[:500]
                        _LOGGER.debug("Error body from %s %s (HTTP %d): %s",
                                      current_method, current_url, response.status, preview)
                    if response.status >= 500:
                        raise PerdisConnectionError(
                            f"{current_method} {current_url} answered HTTP {response.status}")
                    if response.status in (401, 403):
                        raise PerdisAuthError(
                            f"{current_method} {current_url} answered HTTP {response.status}")
                    if response.status == 404 and _looks_like_barracuda_block(html):
                        # The Barracuda WAF in front of some portals answers blocks with HTTP 404
                        # and this page, so the operator can hide its presence. A plain 404
                        # message would send the user chasing an imaginary routing problem.
                        raise PerdisConnectionError(
                            f"{current_method} {current_url} was blocked by the portal's web "
                            f"application firewall (it answered with a Barracuda block page)")
                    response.raise_for_status()
                    return _Page(str(response.url), html, parse_html(html))
            raise PerdisConnectionError(
                f"{method} {url} looped on {current_url} after {max_hops} redirects")
        except aiohttp.ClientResponseError as error:
            # Status 0 means the server closed the connection before answering, so the bare
            # number alone says little; the exception's repr names what happened.
            raise PerdisConnectionError(f"{method} {url} failed: {error!r}") from error
        except (aiohttp.ClientError, TimeoutError) as error:
            raise PerdisConnectionError(f"{method} {url} failed: {error!r}") from error

    def _headers_with_cookies(self, headers: dict[str, str]) -> dict[str, str]:
        """Return `headers` with a ``Cookie`` header built from the private store.

        Cookie values are written verbatim so a raw-Base64 ``BNES_*`` session cookie reaches
        the server unchanged. ASP.NET's ``AspxAutoDetectCookieSupport`` check, which only
        accepts the literal value ``1``, fails as soon as any part of the cookie value is
        quoted or percent-encoded, which is what aiohttp's own ``cookies=`` parameter does.
        """
        if not self._portal_cookies:
            return headers
        cookie_header = "; ".join(f"{name}={value}" for name, value in self._portal_cookies.items())
        return {**headers, "Cookie": cookie_header}

    def _merge_set_cookie(self, raw: str) -> None:
        """Parse one ``Set-Cookie`` header value into the client-local store.

        An empty value — the usual deletion marker — removes the cookie. Everything else is
        kept as-is; the store ignores every attribute (``Path``, ``Domain``, ``Secure``, …)
        because this client only talks to one host and the server's own redirect chain picks
        the right path for each hop.
        """
        try:
            parsed = SimpleCookie()
            parsed.load(raw)
        except Exception:
            return  # malformed Set-Cookie value — nothing to merge
        for name, morsel in parsed.items():
            if morsel.value:
                self._portal_cookies[name] = morsel.value
            else:
                self._portal_cookies.pop(name, None)


def _cookie_name(set_cookie_line: str) -> str:
    """Return the cookie's name from a ``Set-Cookie`` header value, for debug logging only."""
    return set_cookie_line.split("=", 1)[0].strip()


def _looks_like_barracuda_block(body: str) -> bool:
    """True when `body` is the default Barracuda WAF block page."""
    return all(marker in body for marker in BARRACUDA_BLOCK_MARKERS)


def _days(start: date, end: date) -> list[date]:
    """Every date from `start` to `end`, inclusive."""
    return [start + timedelta(days=offset) for offset in range((end - start).days + 1)]


def _reuse_detail(previous: Duty, existing: Duty | None) -> Duty:
    """Carry a shift detailed on an earlier refresh over to this one.

    When the overview still lists the day, its fresh entry is enriched in place; when the overview
    has dropped the day, the remembered entry stands in for it so the shift stays on the roster.
    """
    if existing is None:
        return previous
    ShiftDetail(list(previous.segments)).apply_to(existing)
    return existing


def _error_text(document: Element) -> str:
    """The message a login page shows after a failed attempt."""
    wanted = tuple(element_id.lower() for element_id in ERROR_ELEMENT_IDS)
    for element in document.find_all(where=lambda e: any(part in e.get("id").lower() for part in wanted)):
        if element.text():
            return element.text()
    return ""


def _next_period_control(document: Element) -> PostBack | None:
    """The button or link that shows the next month or week of the roster."""
    for form in parse_forms(document):
        for control in form.postbacks:
            words = normalize_label(control.text).split()
            if (control.text.strip() in NEXT_PERIOD_SYMBOLS
                    or any(word in words for word in NEXT_PERIOD_WORDS)
                    or control.target.lower().endswith(NEXT_PERIOD_TARGETS)):
                return control
    return None
