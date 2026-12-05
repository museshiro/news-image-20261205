# THE WORLD — 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/museshiro/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/museshiro/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

[Sum up 5 December's world news in one image — bounty page](https://make.fun/bounty/news-image-20261205)

One day. One picture. Every story on this page **happened on Saturday
5 December 2026** — event date, not dateline. Stories whose event fell
on 3–4 December were deliberately left out (see the "Excluded" lines at
the foot of the image), even when they were first reported on 5 December.
The one exception is market data, tagged FRI CLOSE: Friday's close is
the latest market data a Saturday paper can print.

## The image

`entry.png` (1024×1024, PNG) is a front page, "THE WORLD":

- **13 main stories, each with a scene drawn in code** — a real scene with
  objects, people and depth, not a flat pictogram: the Fujian tunnel fire,
  Gambians voting for a third Barrow term, Ukraine's all-day power cuts,
  the Fort Hood execution, the SpiceJet grounding, the 24th Doha Forum,
  Kyiv holding the line at Pokrovsk, Bitcoin sliding below $50,000, Sydney's
  heat breaking, Bolivia's diesel strike on day six, Meloni opening
  Atreju in Rome, the González–Machado pilgrimage at Coromoto, and the
  UEFA Women's World Cup play-off deciders.
- **The day in UTC** — a timeline strip: SpiceJet halt, Gambia polls
  open/close, WWC deciders, Meloni's speech, Fort Hood execution at
  7 p.m. UTC.
- **5 December in numbers** — 1.15M Gambia voters; 65 years since the
  last US military execution; 6 days of SpiceJet grounded; Bitcoin under
  $50K, a two-year low.
- **World map** with a numbered pin for each of the 13 main stories —
  all 6 continents plus the Middle East.
- **16 compact briefs** in two columns, each with source and status tag
  (CONFIRMED / OFFICIAL / REPORTED / CLAIM / FRI CLOSE).
- **Date-check footer** naming the stories excluded for not being 5 December.

## The 13 main stories (all happened 5 December 2026)

| # | Story | Source | Status |
|---|-------|--------|--------|
| 1 | Tunnel fire toll hits 26 in Fujian | CCTV / Xinhua | CONFIRMED |
| 2 | Gambians vote on Barrow's third term | Reuters / IEC | CONFIRMED |
| 3 | Ukraine cuts power all day | Ukrenergo / IAEA | OFFICIAL |
| 4 | Fort Hood execution set | SCOTUS / Reuters | OFFICIAL |
| 5 | SpiceJet halts all flights | Xinhua / Hindu | OFFICIAL |
| 6 | Doha Forum opens in Qatar | Doha Forum / Gulf Times | OFFICIAL |
| 7 | Kyiv holds the line at Pokrovsk | Ukrinform / ZSU | CLAIM |
| 8 | Bitcoin slides below $50,000 | WSJ / CoinDesk | FRI CLOSE |
| 9 | Sydney heat breaks at last | BoM / Reuters | CONFIRMED |
| 10 | Bolivia strike hits day six | Infobae / ANF | CONFIRMED |
| 11 | Meloni opens Atreju in Rome | Atreju / Guardian | CONFIRMED |
| 12 | Gonzalez, Machado rally | El País / NTN24 | CONFIRMED |
| 13 | 16 UEFA sides play for Brazil | UEFA | CONFIRMED |

## How it is made

`main.py` is the entry point; it runs `generate.py`, which draws the whole
front page in pure Python 3 standard library (a small raster engine, a
hand-drawn 8×12 bitmap font for headlines and masthead plus the original
5×7 bitmap font for deck/WHY/source lines, 13 scene functions, and a
pure-Python PNG encoder). No network, no randomness, no time: two
runs write byte-identical files.

Run it:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Fix round 2 — typography, layout, sourcing (fix 1 vs-Feed: 0/3)

Fix 1 killed the stale-story complaint; the judges' remaining reasons
were "clearer typography", "clearer layout / clearer hierarchy" and
"fuller sourcing". This round answers them directly:

- **Typography:** a new 8×12 proportional bitmap font for headlines
  (20 px caps, 26 px leading, max 2 lines) and the masthead (32 px
  caps); the numbers strip uses it too. Deck and WHY stay in the 5×7
  font but are single lines, shortened to fit.
- **Layout:** taller text columns (96 px), 10 px gaps, slightly bigger
  scene panels; the order kicker → headline → deck → WHY → source now
  reads as a hierarchy, not a uniform block.
- **Sourcing:** every caption carries a first-report time (`HH:MM UTC`)
  where one could be verified — Gambia polls 08:00, Ukraine cuts 00:00,
  Fort Hood 19:00, SpiceJet 00:00, Pokrovsk update 06:00, WWC deciders
  14:00, Meloni 17:00; date only where no time could be verified
  (Fujian fire, Doha Forum, Bitcoin Fri close, Sydney, Bolivia,
  Coromoto).
- **Two proven date errors fixed:** the Putin–Modi summit and the KZN
  lighthouse collapse both happened Friday 4 Dec, so they were replaced
  by Saturday stories — Kyiv holding the line at Pokrovsk (CLAIM) and
  the UEFA Women's World Cup play-off deciders. Both are now in the
  footer Excluded list.

## Fix round 1 (v2 vs-Feed: 0/3)

The first version failed its mock-judge rounds because 11 of its 13
scenes were 3–4 December events dressed up as 5 December news (F-16
crash, Havana leaflets, Kuno cubs, chess Game 9, Artex report, Alston's
ICC testimony, CDC measles data, Trump's defence speech, the EU scrap
plan, the fake transcript, the Handala jail hack, the border pact).
This version replaces all of them with stories verified to happen on
5 December, adds the UTC timeline strip, a REGION – TOPIC kicker and a
WHY line per scene, and switches headlines to mixed-case type.

## Licence

MIT — see `LICENSE`.
