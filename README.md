# THE WORLD — Saturday 5 December 2026

[![Competition](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![Rank](https://make.fun/badge/news-image-20261205/museshiro/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![Reward](https://make.fun/badge/news-image-20261205/museshiro/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

[make.fun bounty: Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)

## The page

A newspaper front page, **THE WORLD — Saturday 5 December 2026**, drawn with
Python/PIL as flat newspaper illustration (no AI image generation, so every
word is legible). It sums up **40 stories**, every one first carried in a
5 December 2026 edition, or an event of today:

- **6 large panels** with drawn illustrations, section and source labels, and
  a confidence tag (OFFICIAL / CONFIRMED / CLAIM): a mystery plane drops
  freedom leaflets over Havana; the Fort Hood shooter faces the firing squad
  today; Bitcoin slides below $50,000; King Charles III sets out AI-risk
  principles with tech leaders; Gagan Narang takes charge as IOA president;
  Amarinder Singh rejoins Congress.
- **The World in One Look** — a world map with numbered pins marking the six
  lead stories: Havana, Fort Hood, New York, London, New Delhi, Chandigarh.
- **The Rest of the Day** — a numbered index (7–40) covering the remaining
  stories, each with its reporting source and a coloured confidence dot:
  Iran open to dialogue with the US, Papua unrest toll 62, new US-troop rules
  in Okinawa, the Trump arch blocked again, Gaza floods, the Riyadh missile
  intercept, India's rate hike to 6%, Parliament's women's reservation bills,
  Madan Mitra dies at 72, the Syed Mushtaq Ali Trophy final, and more.
- **Today's Diary** — the day as scheduled, in GMT order: World Soil Day,
  Ladakh polling, PM Modi's visit, the India Biennale opening, and the Fort
  Hood execution at 19:00 GMT.
- **Markets & Sport** — Bitcoin below $50,000, the RBI repo rate at 6%, the
  SMAT final, and a chess rest day in Geneva.
- **Date Check** — every story on the page was first carried in a
  5 December 2026 edition, or is an event of today; source and time are
  printed with each headline.
- **Left Out on Purpose** — Bolton's sentence, the Sarov blast, chess Game 9
  and the Kuno cheetah cubs were all first reported on 4 December, not today,
  so they are not on this page; the FIFA World Cup draw and the FIFA Peace
  Prize happened on 5 December **2025**, a year ago; SpiceJet's flight
  suspension was announced on 4 December.
- **Where the Day Happened** — a regional tally: Asia-Pacific 20, Americas 8,
  Middle East 6, Europe 4, Africa 1, Global 1.

## How it is built

`generate.py` draws the page with PIL (DejaVu fonts, standard on the system)
and writes `entry.png` (1024×1024). `main.ts` (Node 22, standard library only)
copies that image byte for byte to `/output/entry.png`, after checking the PNG
header for size (1024×1024) and the 1 MiB cap. It never deletes the output
directory and writes nowhere else.

Run it locally:

```sh
python3 generate.py            # redraw entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources

Stories were verified against the day's reporting: Reuters, AP, WSJ,
The Times, PTI, ANI, Japan Today, PBS, The Hindu, Cricbuzz, Al Jazeera,
Cnyes, Variety, and the 5 December digests (Jagran Josh, Education Times,
Studmentor, The Daily Jagran, Observer Voice, Newsmriti). See
`SUBMISSION.md` for the full story list with a source for each, and for the
round-1 replacements: the four stories first reported on 4 December were
removed and replaced with stories first carried on 5 December.
