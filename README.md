# Rosreestr Scraper — Russian Cadastral Property Records in Python

[![release](https://img.shields.io/github/v/release/2scraper/rosreestr-scraper)](https://github.com/2scraper/rosreestr-scraper/releases)
[![tests](https://github.com/2scraper/rosreestr-scraper/actions/workflows/tests.yml/badge.svg)](https://github.com/2scraper/rosreestr-scraper/actions/workflows/tests.yml)
[![canary](https://github.com/2scraper/rosreestr-scraper/actions/workflows/canary.yml/badge.svg)](https://github.com/2scraper/rosreestr-scraper/actions/workflows/canary.yml)
![python](https://img.shields.io/badge/python-3.9%E2%80%933.12-blue)
[![licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)
![engines](https://img.shields.io/badge/engines-Playwright%20%C2%B7%20Selenium%20%C2%B7%20Puppeteer%20%C2%B7%20Scraper%20API-informational)
![exit](https://img.shields.io/badge/needs-a%20Russian%20exit-orange)

**Rosreestr scraper** — an open-source (MIT) Python tool that reads Rosreestr's online reference service at lk.rosreestr.ru and writes cadastral value, object type, area, status, registration and valuation dates, purpose, and registered rights and encumbrances to JSON or CSV, by cadastral number or for every object at an address. The service answers only Russian addresses — from a Belgian exit on 2026-09-29 every Rosreestr host timed out — so it needs a Russian exit: a Scraping Browser API profile with `country-ru` or a 2Captcha proxy with a `-region-ru` login. Use it to monitor a watchlist of objects for re-valuations, status changes and rights registered or lifted, comparing two runs with `diff_runs.py`.

Look real-estate objects up in **Rosreestr's online reference service**
([lk.rosreestr.ru — «Справочная информация по объектам недвижимости в режиме
online»](https://lk.rosreestr.ru/eservices/real-estate-objects-online)) and
get JSON/CSV back: cadastral value, object type, area, status, registration
and valuation dates, floor, purpose, permitted use, and the registered rights
and encumbrances — by **cadastral number**, or **every object at an address**.

Playwright is the primary engine; Selenium, pyppeteer and the 2Captcha
Scraper API run the same flow and write the same rows.

```bash
python3 playwright_scraper.py --cad-number 77:01:0001044:3030
```

```json
{
  "sku": "77:01:0001044:3030",
  "title": "Москва, Тверской, ул. Тверская, д. 13, пом. III",
  "price": 123431740.67, "currency": "RUB",
  "category": "Помещение", "area": 479.8, "area_unit": "кв.м",
  "status": "actual", "level_floor": "5", "purpose": "Нежилое",
  "reg_date": "2013-03-22", "cad_cost_determination_date": "2025-01-01"
}
```

## Example output

The full record from `sample_output.json`:

```json
{
  "source": "lk.rosreestr.ru",
  "scraped_at": "2026-09-29T09:29:54.048253+00:00",
  "url": "https://lk.rosreestr.ru/eservices/real-estate-objects-online?cadNumber=77%3A01%3A0001044%3A3030",
  "sku": "77:01:0001044:3030",
  "title": "Москва, Тверской, ул. Тверская, д. 13, пом. III",
  "price": 123431740.67,
  "currency": "RUB",
  "category": "Помещение",
  "page": 1,
  "position": 1,
  "query": "77:01:0001044:3030",
  "detail_level": "full",
  "object_type_code": "002001003000",
  "status": "actual",
  "cad_quarter": "77:01:0001044",
  "area": 479.8,
  "area_unit": "кв.м",
  "main_characteristics": [
    {
      "type": "Площадь",
      "value": 479.8,
      "unit": "кв.м"
    }
  ],
  "region": "Москва",
  "reg_date": "2013-03-22",
  "cancel_date": null,
  "cad_cost_determination_date": "2025-01-01",
  "cad_cost_registration_date": "2025-12-13",
  "info_update_date": "2025-12-13",
  "land_category": null,
  "permitted_use": null,
  "purpose": "Нежилое",
  "floors": null,
  "underground_floors": null,
  "level_floor": "5",
  "wall_material": null,
  "year_built": null,
  "year_commissioned": null,
  "ownership_type": null,
  "parent_cad_number": null,
  "child_cad_numbers": null,
  "old_numbers": [
    {
      "type": "Инвентарный номер",
      "number": "III"
    }
  ],
  "rights": null,
  "encumbrances": null,
  "list_kind": null,
  "status_code": "1"
}
```

Full sample: [sample_output.json](sample_output.json) · 5 rows (one full record and four address-search lines), 41 columns, collected 2026-09-29 over a Russian exit. `rights` and `encumbrances` carry only numbers, dates and types: the public service does not show who holds them.

## Requirements and access

| | |
|---|---|
| Runtime | Python 3.9 or newer; Playwright with its Chromium (primary) or pyppeteer; Selenium only through an IP-allowlisted Russian exit; the Scraper API client for the address search and dictionaries — one engine per virtualenv |
| Coverage | Rosreestr's online reference service (lk.rosreestr.ru): a full record by cadastral number — cadastral value, object type, area, status, registration and valuation dates, floor, purpose, permitted use, rights and encumbrances — or every object at an address as list lines, plus the site's code dictionaries. All nine object kinds. See [Coverage and limitations](#coverage-and-limitations) |
| Required for the documented scenario | **A Russian exit**: a 2Captcha Scraping Browser API profile with `country-ru` in `ROSREESTR_CDP_ENDPOINT`, or a 2Captcha proxy with a `-region-ru` login (`--local`). The service answers only Russian addresses: every host timed out from a Belgian exit (2026-09-29) and from a Hetzner server (2026-12-02) |
| Required for a full record | **A 2Captcha key** (`TWOCAPTCHA_KEY`): every full record costs one image captcha, $0.001 per solve as measured; the Scraping Browser's own auto-solve has not answered this captcha |
| Free on a Russian exit | The address search and the dictionaries: no captcha, no key |
| Optional: 2Captcha Scraper API | `scraper_api_client.py`: the address search and dictionaries with no browser, routed through your Scraping Browser profile; it cannot fetch full records |
| Optional: fingerprint | `--fingerprint` for a local browser; not measured on this site |
| Not needed | A Gosuslugi (ESIA) account |
| Measured | 2026-09-29, thirteen engine runs over a Russian exit; the canary over a `country-ru` profile, green on 2026-12-02 at commit `621ae4b`. See [Verification](#verification) |

## Quick start

```bash
git clone https://github.com/2scraper/rosreestr-scraper.git
cd rosreestr-scraper
python3 -m venv venv && . venv/bin/activate
pip install --require-hashes -r requirements-playwright.lock
python -m playwright install chromium
cp .env.example .env    # ROSREESTR_CDP_ENDPOINT (country-ru) and TWOCAPTCHA_KEY

python3 playwright_scraper.py --cad-number 77:01:0001044:3030
```

One full record, one image captcha. The free half needs only the Russian
exit: `--mode address --address "Москва, ул. Тверская, д. 13"`.

It writes three files to the current directory (`--out` names them,
default `rosreestr_objects`):

* `rosreestr_objects.json` and `rosreestr_objects.csv` — one row per object;
* `rosreestr_objects.meta.json` — status, the queries not found or failed,
  `captcha_solves`, `captcha_cost` and `captcha_rejected`;
* `rosreestr_objects.last_attempt.json` — the same record for the most recent
  run, written on every run. A run that saved no rows leaves the previous
  output and its `.meta.json` alone, and says why it failed here.

If the run does not end with exit 0:

* **exit 3, blocked** — the site kept refusing the captcha answers
  (`--captcha-attempts`, 3 by default), or refused the request.
* **exit 4, nothing found** — every query answered "no such object".
* **exit 5 or 6, not obtained or partial** — 5: nothing obtained: no
  Russian exit (the page never loads), a dead proxy, the browser never
  started, no 2Captcha key or `--max-solves` already spent; 6: some
  queries answered and some failed (`queries_failed`). See
  [Exit codes](#exit-codes).

Setup, `.env` and exit codes for the whole family:
[How to run the 2scraper scrapers](https://2captcha.com/h/how-to-run-2scraper-open-source-scrapers).

## Coverage and limitations

- **A Russian exit is required**, for the free half too.
- **The address search returns at most 100 lines**, not always the same
  100; such queries are listed in `address_capped`. Narrow the address.
- **The address search ignores the object kind**; `--list-kind` filters
  after the site chose its 100.
- **Some captcha answers are refused** by the site (3 of 16 on
  2026-09-29); `--captcha-attempts` retries with a fresh image.
- **Not implemented**: the search by restriction-of-right number, by
  previously assigned number and by right number.
- **Not collected, on purpose**: the cadastral engineer's name, phone and
  certificate number, and who holds a right.

See [Traps that look like bugs](#traps-that-look-like-bugs).

## Examples

- [Rosreestr scraper on 2scraper.com](https://2scraper.com/scrapers/rosreestr-scraper/) — what it collects, requirements and related scrapers on one page.
- [How to run the 2scraper scrapers: setup, proxies, exit codes and access modes](https://2captcha.com/h/how-to-run-2scraper-open-source-scrapers) — installation, `.env`, `.meta.json` for the whole family.
<!-- guide link when published -->

Commands for a file of numbers, an address with `--details`, the
dictionaries and a captcha scan are under [Usage](#usage); a watchlist with
`diff_runs.py` is under [Monitoring](#monitoring).

## Verification

| Date, commit | Check | Conditions | Result |
|---|---|---|---|
| 2026-12-02, `621ae4b` | Quick start install | a fresh virtualenv, Python 3.13, `pip install --require-hashes -r requirements-playwright.lock` (Playwright 1.63.0) | installs; every flag in the Quick start commands is in `--help` |
| 2026-12-02, `621ae4b` | Quick start over a Russian exit | — | not re-run in this pass: it needs a paid `country-ru` profile and a paid solve; the canary below ran the same lookup |
| 2026-12-02, `621ae4b` | The free address search with no Russian exit | a Hetzner datacentre address, `--local`, no `.env` | the service page did not load within 60 s: **exit 5**, nothing written, and the log names the Russian exit it needs |
| 2026-12-02, `621ae4b` | Offline suite | `smoke_test.py` and `.github/ci_checks.py --all`, core requirements only | passed |
| 2026-12-02, `621ae4b` | [Canary](https://github.com/2scraper/rosreestr-scraper/actions/workflows/canary.yml), run by hand | a GitHub runner over a `country-ru` Scraping Browser profile | **green**: the address search 100 lines and 5 of 5 dictionaries with no captcha; the full record of `77:01:0001044:3030` (123,431,740.67 RUB) after 3 image solves, 2 of them refused by the site |
| 2026-10-26 to 2026-11-30 | Canary, weekly | the same, needing the `ROSREESTR_CDP_ENDPOINT` and `TWOCAPTCHA_KEY` secrets | red: neither job could connect to the stored endpoint (`deny_no_user` on the last three), so those runs tested nothing. Both secrets were renewed on 2026-12-02 |
| 2026-09-29 | Thirteen engine runs | a Russian exit: the Scraping Browser and a residential proxy | every one exit 0; 9 paid solves, 1 refused. See [What was measured](#what-was-measured-2026-09-29) |

## Two things to know first

**1. The service answers only Russian addresses.** From a Belgian exit on
2026-09-29 every Rosreestr host timed out at the TCP connect — no refusal
page, no status, silence. You need a Russian exit: a
[Scraping Browser API](https://2captcha.com/scraper/browser-api) profile with
`country-ru`, or a [2Captcha proxy](https://2captcha.com/proxy) (also sold as
2prx.com) with a `-region-ru` login.

**2. Every full record costs one image captcha.** The page says so itself —
one captcha "позволяет просмотреть информацию об одном объекте" — and it is
one-use: re-sending a spent answer returns `406 Wrong captcha`. The
**address search is free**: it lists every object at an address (number,
address, kind, current or not) with no captcha at all.

No Gosuslugi (ESIA) login is needed or used.

## What was measured (2026-09-29)

Thirteen engine runs through a Russian exit ended with exit 0. Figures come
from each run's own `.meta.json`; dictionary and scan runs write their own
JSON instead and have none.

| Run | Engine | Route | Result |
|---|---|---|---|
| 3 cadastral numbers | Playwright | Scraping Browser | 2 records + 1 "no such object", complete; 4 solves, 1 refused by the site and re-solved |
| 1 cadastral number | Playwright | residential proxy (`--local`) | 1 record, 1 solve |
| 1 cadastral number | pyppeteer | Scraping Browser | 1 record, 1 solve |
| 1 cadastral number | pyppeteer | residential proxy (`--local`) | 1 record, 1 solve |
| address, list (×4) | Playwright ×2, pyppeteer, Scraper API | Scraping Browser | 100 lines each, 0 captchas |
| address + `--details` | Playwright | Scraping Browser | 100 lines, 2 of them full records, 2 solves |
| dictionaries (×2) | Playwright, Scraper API | Scraping Browser | 5 dictionaries, 0 captchas |
| `--mode scan` (×2) | Playwright | Scraping Browser | the service page's image captcha found (by the second run; the first read the page before it had painted, since fixed) |

Across them: **9 paid image solves, 1 refused**, each **$0.001**, taking
**7.1 to 61.4 s** where the log kept the timing. The runs that failed —
Selenium through a login proxy, the Scraper API's own exits, the Scraping
Browser answering HTTP 500 for a few minutes — are described in
[TROUBLESHOOTING.md](TROUBLESHOOTING.md). Selenium, which can use neither
the Scraping Browser nor a login proxy, was not run against the site; it
passes the same end-to-end suite against a local replica.

## Install

One engine per virtualenv — the engines' own dependency pins collide.

```bash
python3 -m venv venv && . venv/bin/activate
pip install --require-hashes -r requirements-playwright.lock   # or: pip install -r requirements.txt -r requirements-playwright.txt
python -m playwright install chromium
cp .env.example .env    # then fill in what you have
python3 env_config.py   # says what was picked up, never the values
```

`.env`:

| Variable | What |
|---|---|
| `TWOCAPTCHA_KEY` | 2Captcha API key — pays for the image captchas (and the Scraper API) |
| `ROSREESTR_CDP_ENDPOINT` | `ws://{login}-country-ru-pid-{profileId}:{password}@cb.2captcha.com:9222`, as the Browser API dashboard gives it |
| `ROSREESTR_PROXY` | `http://{user}:{password}@ru.proxy.2captcha.com:2334` with a `-region-ru` login |
| `ROSREESTR_URL` | the service page; leave the default |

With both an endpoint and a proxy in `.env`, the Scraping Browser is used;
`--local` launches your own browser on the proxy instead. Credentials never
go on the command line.

## Usage

```bash
# full records, one captcha each
python3 playwright_scraper.py --cad-number 77:01:0001044:3030 --cad-number 77:01:0001044:2981
python3 playwright_scraper.py --input numbers.txt --out objects      # one per line, # comments ok

# every object at an address — free
python3 playwright_scraper.py --mode address --address "Москва, ул. Тверская, д. 13"
python3 playwright_scraper.py --mode address --address "..." --list-kind PARCEL
python3 playwright_scraper.py --mode address --address "..." --details --max-objects 20

# the site's code dictionaries: the nine object kinds, land categories, permitted uses, purposes
python3 playwright_scraper.py --mode dictionaries --out codes

# look for a captcha on the site's pages and let the Scraping Browser's auto-solve try each
python3 playwright_scraper.py --mode scan

# the free half with no browser at all
python3 scraper_api_client.py --mode address --address "Москва, ул. Тверская, д. 13"
```

Output: `<out>.json`, `<out>.csv`, `<out>.meta.json` and
`<out>.last_attempt.json` (default `--out rosreestr_objects`). The output
directory is checked before a browser starts: one that cannot be written is
exit 2, not a lookup paid for and then lost.

### The nine object kinds

The brief's "all categories" are the site's own `OBJECT_TYPE_CODES`, all of
which a lookup returns: Земельный участок, Здание, Помещение, Сооружение,
Объект незавершенного строительства, Предприятие как имущественный комплекс,
Единый недвижимый комплекс, Машино-место, Иной объект недвижимости.

### Options

| Flag | Default | |
|---|---|---|
| `--mode` | `cadastral` | `cadastral` · `address` · `dictionaries` · `scan` |
| `--cad-number` / `--input` | | the numbers to look up (repeatable / a file); a number given twice is looked up and paid for once |
| `--address` | | for `--mode address` (repeatable) |
| `--list-kind` | all | `OKS` / `FLAT` / `PARCEL` — the site's own label; filtered here, see below |
| `--details`, `--max-objects` | off, 20 | full records for the objects an address lists |
| `--scan-url` | | an extra page for `--mode scan` (repeatable) |
| `--twocaptcha-key` | `TWOCAPTCHA_KEY` | an empty value (`--twocaptcha-key ""`) means no key for this run; the same goes for `--cdp-endpoint ""` and `--proxy ""` |
| `--captcha-attempts` | 3 | paid solves per record before giving up |
| `--max-solves` | queries × attempts | a hard cap on paid solves for the whole run |
| `--autosolve-wait` | 15 | seconds the Scraping Browser's auto-solve gets first |
| `--solve-captcha never` | | never pay; records then need auto-solve |
| `--report-correct` | off | also report accepted answers (wrong ones always are) |
| `--delay`, `--retries`, `--retry-delay` | 2, 1, 5 | pacing |
| `--cdp-endpoint`, `--proxy`, `--proxy-file`, `--proxy-rotate`, `--local` | | where the browser runs; `--proxy-rotate per-page` is for `--mode cadastral` only |
| `--fingerprint`, `--fp-country`, `--fp-tags`, `--locale` | | identity of a local browser |
| `--headless` / `--headful`, `--dump-html DIR`, `--allow-empty`, `--format` | | |

Every engine takes exactly the same flags — they are built by one parser.
A flag the chosen mode would ignore (`--cad-number` with `--mode address`,
`--details` outside it, `--scan-url` outside `--mode scan`, ...) and a
`--url` that is not http(s) are refused with exit 2.

## How a captcha is answered

1. **The Scraping Browser's auto-solve goes first.** Every session over
   `--cdp-endpoint` sends `Captcha.setAutoSolve`; each captcha waits
   `--autosolve-wait` for it. Measured honestly: it has not answered this
   site's image captcha once (0 `Captcha.*` events in every run on
   2026-09-29), so after two silent waits it gets 3 s instead.
2. **Then 2Captcha's image solver** — `ImageToTextTask` with
   `languagePool: "rn"`, because the five characters are Cyrillic more often
   than Latin.
3. **The site checks the answer itself** (`GET /account-back/captcha/{text}`,
   200 or 403). A refused answer is reported (`reportIncorrect`), a fresh
   image is solved — up to `--captcha-attempts`, never past `--max-solves`.

The image sent to 2Captcha is the image's own bytes, read from the page
(its `blob:` URL, or a canvas if the page has revoked it), not a screenshot:
after a lookup the page scrolls to the answer, and a screenshot of the
image's box captured the site's fixed header instead. An image is sent only
once it has fully loaded and only if no answer was bought for it already —
the page shows the next image a moment after fetching it, and reading it on
the fetch sent the spent one.

The sidecar records `captcha_solves` (image tasks 2Captcha accepted — a task
it refused, e.g. for a zero balance, is not counted), `captcha_cost` (summed
from 2Captcha's own reported `cost`), `captcha_rejected` and `autosolved`:
the bill, measured. It also records the run's `query_spec` (mode, filters,
`--details` reach), which `diff_runs.py` requires to match, and
`malformed_rows` — elements of the site's answers that were not records and
were left out rather than silently dropped.

`--mode scan` reports a captcha as `solved` only when the page, read again
after the token went in (or after auto-solve said it finished), no longer
shows it; `token_injected` and `site_verified` are recorded separately.

## Output

One row per object. The first ten columns are this scraper family's common
prefix; the rest are Rosreestr's.

| Column | |
|---|---|
| `source`, `scraped_at`, `url` | `url` opens the object through the page's own `?cadNumber=` |
| `sku` | the cadastral number |
| `title` | the address as the site renders it |
| `price`, `currency` | the cadastral value, and `RUB` because the site labels it "(руб)"; both null when the site states no value |
| `category` | the object kind in the site's words (null on list lines it does not state) |
| `page`, `position` | which query of the run, and the position in its answer |
| `query`, `detail_level` | what was asked; `full` (a record) or `list` (an address-search line) |
| `object_type_code`, `status` | `actual` / `cancelled` (list lines: `actual` / `not_actual`) |
| `cad_quarter`, `area`, `area_unit`, `main_characteristics`, `region` | |
| `reg_date`, `cancel_date`, `cad_cost_determination_date`, `cad_cost_registration_date`, `info_update_date` | ISO dates |
| `land_category`, `permitted_use`, `purpose` | decoded through the site's own dictionaries |
| `floors`, `underground_floors`, `level_floor`, `wall_material`, `year_built`, `year_commissioned`, `ownership_type` | |
| `parent_cad_number`, `child_cad_numbers`, `old_numbers` | |
| `rights`, `encumbrances` | `[{number, date, type}]` — never who holds them: the public service does not show it |
| `list_kind` | list lines: the address search's own `OKS` / `FLAT` / `PARCEL` |
| `status_code` | full records: the site's own status code, verbatim (`status` maps `"1"` to actual and anything else to cancelled, as the site's card does) |

**Not in the output, on purpose:** the cadastral engineer's name, phone and
certificate number. The service returns them with every record; they
identify a private person, and no use of this data needs them.

A sample cut from real runs: [`sample_output.json`](sample_output.json) /
[`.csv`](sample_output.csv).

### Exit codes

| | |
|---|---|
| `0` | every query answered (some may be "no such object" — listed in `queries_not_found`) |
| `2` | bad usage |
| `3` | blocked: the captcha kept being refused, or the site refused the request |
| `5` (no key / cap) | a lookup needed a paid captcha and there was no 2Captcha key, or `--max-solves` was already spent: the site refused nothing, so this is not exit 3 (`queries_failed` in `<out>.last_attempt.json` names `captcha_no_key` / `captcha_budget_exhausted`; with some rows the run is `6`) |
| `4` | every query answered "no such object" (or nothing of the `--list-kind` asked); nothing written (`--allow-empty` to write an empty table) |
| `5` | nothing obtained — no Russian exit, a dead proxy, the browser never started, or an answer that was not the site's contract (an error object, a non-2xx status, records without a cadastral number) |
| `6` | partial: some answered, some failed (`queries_failed`, by input position and reason) |

A run that obtains nothing never overwrites a previous good output or its
`.meta.json`; its own status and `queries_failed` are in
`<out>.last_attempt.json`, which every run writes.

## Traps that look like bugs

- **The address search returns at most 100 lines — and not always the same
  100.** Two calls 25 s apart returned 100 each with only 94 in common, in a
  different order. Such queries are listed in `address_capped`. Narrow the
  address (house, building, room); nothing else helps.
- **The address search ignores the object kind.** `objType=PARCEL`, `OKS`,
  `FLAT` and the object-type codes all returned the same 100 mixed lines, so
  `--list-kind` filters on this side, after the site chose its 100.
- **Some answers are refused.** Of 16 image solves on 2026-09-29 (7 in
  hand-run probes, 9 in engine runs) the site refused 3; why is not always
  clear — one refused answer matched the image as a person reads it. That is
  what `--captcha-attempts` is for; exit 3 means every attempt failed.
- **The Scraping Browser may answer HTTP 500 for a few minutes** right after
  a run on the same profile (one live connection per `pid`); the engines
  try 5 times, 5 s apart. Profile credentials also expire — take fresh ones.
- **`rosreestr.gov.ru` pages never load in `--mode scan`**, so they are no
  longer in its default list (the service page and `/login` are; `/login`
  redirects to Gosuslugi). Through the Scraping Browser's Russian exit every
  one closed the connection (`ERR_CONNECTION_CLOSED`, 2026-09-29); through a
  Russian residential proxy every one failed with
  `ERR_CERT_AUTHORITY_INVALID` (2026-12-07): the host's certificate chains
  to the Russian Trusted Root CA, which Chrome does not trust. Add one with
  `--scan-url` to check again.

More in [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Engines

| Engine | Scraping Browser | Authenticated proxy | Live-tested against the site |
|---|---|---|---|
| `playwright_scraper.py` (primary) | yes, with auto-solve | yes | yes, both routes |
| `puppeteer_scraper.py` | yes, with auto-solve | yes (via the CDP Fetch domain) | yes, both routes |
| `selenium_scraper.py` | **no** | **no** | end-to-end suite only |
| `scraper_api_client.py` | through `cdpurl` | — | yes: address + dictionaries |

- **Selenium cannot use the Scraping Browser** — its endpoint authenticates
  on the WebSocket upgrade and chromedriver has nowhere to put a password —
  **nor an authenticated proxy**: Chrome's `--proxy-server` takes no
  credentials (measured: they are dropped with a warning and the exit
  refuses the connection). It needs an IP-allowlisted Russian exit.
- **pyppeteer is effectively unmaintained**; its bundled Chromium is from
  2018, so set `PYPPETEER_EXECUTABLE_PATH` to a current one. Its own
  `page.authenticate()` no longer works on current Chrome (the CDP method it
  uses is gone); this engine answers the proxy's challenge itself.
  It also pins `urllib3<2`, and 1.26.20 (the last 1.x) carries published
  advisories fixed only in 2.x — seven as of 2026-10-15. They cannot be
  cleared while this engine exists; if that matters to you, use Playwright,
  whose lock has none.
- **The Scraper API cannot fetch full records.** A record's captcha belongs
  to the page session that showed it; a Scraper API task has no session. Its
  own exits reached the site for a tiny request and timed out on the address
  search (twice), so it is routed through your Scraping Browser via `cdpurl`.
  Each task then opens its own connection to that profile, and a task sent
  within ~2 s of the previous one was answered HTTP 422 "CDP endpoint
  unavailable" (2026-12-10), so tasks on one profile are spaced 10 s apart
  and each dictionary is retried like an address (`--retries`).

## What the paid products buy you here

| Product | What it does on this site |
|---|---|
| [Scraping Browser API](https://2captcha.com/scraper/browser-api) | the Russian exit, a managed browser and `Captcha.setAutoSolve` in one; the route every engine run above used |
| [Captcha solving](https://2captcha.com/api-docs/normal-captcha) | the image on every full record — required for `--mode cadastral`, $0.001 a record as measured |
| [Proxies](https://2captcha.com/proxy) (2prx.com) | a Russian exit for your own local browser (`--local`) |
| [Scraper API](https://2captcha.com/scraper/scraper-api/api) | the free address search and dictionaries without any browser |
| [Fingerprints](https://2captcha.com/fingerprints/api) | a consistent identity for a local browser (`--fingerprint`); not measured on this site — nothing here required it |

What is NOT needed: a Gosuslugi account, and — for the address search and the
dictionaries — any captcha at all.

## Monitoring

```bash
python3 playwright_scraper.py --input watchlist.txt --out "objects_$(date +%F)"
python3 diff_runs.py --old objects_2026-09-01.json --new objects_2026-10-01.json --fail-on-change
```

`diff_runs.py` reports re-valuations, status changes (an object
deregistered), and rights or encumbrances registered or lifted. It refuses
to compare a partial run, two runs of different inputs or modes, or a data
file that does not match its sidecar — each would report artefacts as
changes.

## Development

```bash
python3 smoke_test.py          # offline, no network, no key, no browser
python3 smoke_test.py --e2e    # + every installed engine, end to end, against tests/mock_site.py
```

`tests/mock_site.py` is a local stand-in built from the site's measured
behaviour — the real form ids, the blob-URL captcha image, the one-use
answer, the real answer bodies — so each engine is driven with a real browser
on every commit. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md).

Not implemented, and said so: the page's other three search types (by
restriction-of-right number, by previously assigned number, by right number)
— their request bodies were not observed, and this repo does not guess one.

## Legal

This tool reads a public government reference service the way its own page
does. You are responsible for how you use it: the service's terms, the
volume you send, and data-protection law where you are — the records are
about property, but addresses and rights can relate to people. The
cadastral engineer's personal data is deliberately not collected.

MIT licence.

## FAQ

### Does Rosreestr have a public API?

This repository does not use one. It reads the online reference service at
lk.rosreestr.ru the way its own page does: the address search and the
dictionaries answer the page's own requests with no captcha, and a full
record is requested after the page's image captcha is answered. No
Gosuslugi (ESIA) login is used.

### Is there a Rosreestr scraper API?

No hosted API: this is a command-line tool you run yourself, and one command
writes the rows to JSON or CSV with a `.meta.json` file beside them that
records whether the run completed. To run it on a schedule, put the
[Quick start](#quick-start) command in cron or a CI job.

### Is it legal to scrape lk.rosreestr.ru?

This is not legal advice. Reading a public government reference service is
permitted in many jurisdictions, but the service's terms, the volume you
send and data-protection law differ between countries, and addresses and
rights can relate to people. The tool does not collect the cadastral
engineer's personal data or who holds a right. Keep the request rate low and
do not collect personal data without a lawful basis.

### Why does Rosreestr block headless browsers or datacenter IPs?

It does not answer outside Russia at all, whatever the client: from a
Belgian exit on 2026-09-29 every host timed out at the TCP connect, with no
refusal page, and a Hetzner server got the same on 2026-12-02. From a
Russian exit it serves headless browsers; what it asks for is an image
captcha on every full record, which the site checks itself.

### How do I run the Rosreestr scraper on a server?

Put a `country-ru` Scraping Browser API endpoint in `ROSREESTR_CDP_ENDPOINT`
and a key in `TWOCAPTCHA_KEY` in `.env`, then run the
[Quick start](#quick-start) command: the browser runs remotely, so no display
is needed. Cap paid solves with `--max-solves`. A profile allows one live
connection, so give a scheduled job its own. Branch on the exit code and on
`status` in the `.meta.json`.

### What fields does the scraper return?

41 columns per object, in the same order in JSON and CSV: `sku` (the
cadastral number), `title` (the address), `price` (the cadastral value) and
`currency`, `category`, `status`, `area`, `region`, the registration and
valuation dates, `land_category`, `permitted_use`, `purpose`, floors, year
built, parent and child numbers, `rights` and `encumbrances`, and
`detail_level` (`full` or an address-search `list` line). See
[Output](#output).

### How often does it break when lk.rosreestr.ru changes?

A weekly canary runs the free address search and dictionaries and one full
record over a `country-ru` profile. It was red from 2026-10-26 to
2026-11-30 because its stored credentials no longer connected, and green
again on 2026-12-02 once they were renewed. Fixes are recorded in
[CHANGELOG.md](CHANGELOG.md).

## Related scrapers

Same CLI conventions, same output contract (one row per item, JSON or CSV, a `.meta.json` sidecar and shared exit codes):

- [Skyscanner scraper](https://github.com/2scraper/skyscanner-scraper) — Route and dates in — every itinerary with price, airline…
- [Spinny scraper](https://github.com/2scraper/spinny-scraper) — Used-car listings and car detail pages
- [Vrbo scraper](https://github.com/2scraper/vrbo-scraper) — Vacation rental prices, ratings and property details…
- [Webmotors scraper](https://github.com/2scraper/webmotors-scraper) — Car and motorcycle listings from Brazil's webmotors.com.br…
- [Zimmo scraper](https://github.com/2scraper/zimmo-scraper) — Zimmo.be sale and rent listings
- [Autotrader scraper](https://github.com/2scraper/autotrader-scraper) — US car listings with VIN, fee-inclusive price, KBB fair…

All scrapers: [github.com/2scraper](https://github.com/2scraper) · Need another site? [Open a request](https://github.com/2scraper/.github/issues/new?title=%5BScraper%20request%5D%20)
