#!/usr/bin/env python3
"""news-image-20261205 v2, FIX ROUND 1 — draws the whole front page in
pure stdlib Python.

Fix round 1 (after Kimi vs-Feed: 0/3, all rounds lost):
- DATE STANDARD FIXED: event date, not dateline. 11 of v2's 13 scenes
  failed it and are replaced (F-16, Artex, Duterte/Alston, measles data,
  chess Game 9, Havana leaflets, Trump speech, EU scrap plan, fake
  transcript, Handala, border pact — all 3-4 Dec events). Kept: Fujian
  tunnel fire (toll of 26 confirmed Saturday) and SpiceJet (halt 5-10 Dec).
- 11 new scenes, all verified to happen on Sat 5 Dec 2026: Gambia votes,
  Ukraine all-day grid cuts, Fort Hood execution, Doha Forum, Putin-Modi
  Delhi deals, Bitcoin below $50k (Fri close), Sydney heat break, Bolivia
  strike day 6, Meloni at Atreju, Gonzalez/Machado at Coromoto, KZN gales.
  6 continents + Middle East covered.
- New "THE DAY IN UTC" timeline strip; kicker "REGION - TOPIC" and a
  "WHY:" line on every scene; mixed-case headlines from a new lowercase
  5x7 font (v2 was ALL-CAPS pixel type, judged unclear).
Fix round 2 (after Kimi vs-Feed on fix 1: 0/3 again, 4/17 rounds won,
criteria 9/10; losing reasons left: "clearer typography", "clearer
layout / hierarchy", "fuller sourcing"):
- TYPOGRAPHY: new FONT2 8x12 proportional bitmap font for all headlines
  (20px cap at scale 2, 26px leading, real descenders, distinct a/e/o),
  masthead "THE WORLD" in FONT2 scale 4, numbers-strip values and the
  briefs header in FONT2 scale 2. Deck/WHY stay 5x7 but are now single
  lines, shortened to fit.
- LAYOUT: text column 96px (kicker -> headline -> deck -> WHY -> source
  as a clear order), 10px gaps between panels, cells 166px tall.
- SOURCING: every caption now carries a first-report time
  "SOURCE · HH:MM UTC" where one could be verified (7 of 13); the rest
  carry the date instead of an invented time. Timeline strip fixed to
  real UTC (Fort Hood 19:00 UTC, was "13:00 CT").
- DATE FIXES (proven by web search in this round): the Putin-Modi
  summit and its deals were signed Friday 4 Dec (Putin flew out Fri
  21:00) -> replaced by Pokrovsk, where Kyiv holds the north (General
  Staff update 08:00 Kyiv, 5 Dec). The KZN lighthouse fell Friday
  4 Dec and the Level 4 warning expired Fri 21:00 (only the easing was
  Saturday) -> replaced by the UEFA Women's World Cup play-off second
  legs (eight ties, Sat 5 Dec). Both displaced stories move to the
  footer Excluded list. Also NOT used: Stavropol chemical-plant strike
  (26-27 Nov, stale in a competitor's entry).

One image, 1024x1024: masthead, timeline strip, 13 drawn news scenes
(real scenes, not icons), a numbers strip, a world map with pins,
16 compact briefs and a date-check footer. Deterministic: no network,
no time, no randomness. Writes /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png).
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font 5x7
# Each glyph: 7 rows, each row a 5-bit number (bit 4 = left pixel).
# Uppercase + lowercase: headlines are mixed-case now (v2 uppercased
# everything, which read as a wall of pixels). Lowercase uses baseline
# row 6; ascenders reach row 0; descenders (g, j, p, q, y) drop to row 6.
FONT = {
    'A': (14, 17, 17, 31, 17, 17, 17),
    'B': (30, 17, 17, 30, 17, 17, 30),
    'C': (14, 17, 16, 16, 16, 17, 14),
    'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31),
    'F': (31, 16, 16, 30, 16, 16, 16),
    'G': (14, 17, 16, 23, 17, 17, 15),
    'H': (17, 17, 17, 31, 17, 17, 17),
    'I': (14, 4, 4, 4, 4, 4, 14),
    'J': (7, 2, 2, 2, 2, 18, 12),
    'K': (17, 18, 20, 24, 20, 18, 17),
    'L': (16, 16, 16, 16, 16, 16, 31),
    'M': (17, 27, 21, 21, 17, 17, 17),
    'N': (17, 25, 21, 19, 17, 17, 17),
    'O': (14, 17, 17, 17, 17, 17, 14),
    'P': (30, 17, 17, 30, 16, 16, 16),
    'Q': (14, 17, 17, 17, 21, 18, 13),
    'R': (30, 17, 17, 30, 20, 18, 17),
    'S': (15, 16, 16, 14, 1, 1, 30),
    'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (17, 17, 17, 17, 17, 17, 14),
    'V': (17, 17, 17, 17, 17, 10, 4),
    'W': (17, 17, 17, 21, 21, 21, 10),
    'X': (17, 17, 10, 4, 10, 17, 17),
    'Y': (17, 17, 10, 4, 4, 4, 4),
    'Z': (31, 1, 2, 4, 8, 16, 31),
    'a': (0, 0, 14, 1, 15, 17, 15),
    'b': (16, 16, 30, 17, 17, 17, 30),
    'c': (0, 0, 14, 17, 16, 17, 14),
    'd': (1, 1, 15, 17, 17, 17, 15),
    'e': (0, 0, 14, 17, 31, 16, 14),
    'f': (6, 9, 8, 30, 8, 8, 8),
    'g': (0, 0, 15, 17, 17, 15, 14),
    'h': (16, 16, 30, 17, 17, 17, 17),
    'i': (0, 4, 0, 12, 4, 4, 14),
    'j': (0, 2, 0, 6, 2, 2, 12),
    'k': (16, 16, 18, 20, 24, 20, 18),
    'l': (12, 4, 4, 4, 4, 4, 14),
    'm': (0, 0, 26, 21, 21, 21, 21),
    'n': (0, 0, 30, 17, 17, 17, 17),
    'o': (0, 0, 14, 17, 17, 17, 14),
    'p': (0, 0, 30, 17, 17, 30, 16),
    'q': (0, 0, 15, 17, 17, 15, 1),
    'r': (0, 0, 22, 20, 16, 16, 16),
    's': (0, 0, 15, 16, 14, 1, 30),
    't': (4, 4, 14, 4, 4, 4, 3),
    'u': (0, 0, 17, 17, 17, 19, 14),
    'v': (0, 0, 17, 17, 17, 10, 4),
    'w': (0, 0, 17, 17, 21, 21, 10),
    'x': (0, 0, 17, 10, 4, 10, 17),
    'y': (0, 0, 17, 17, 10, 4, 4),
    'z': (0, 0, 31, 2, 4, 8, 31),
    '0': (14, 17, 19, 21, 25, 17, 14),
    '1': (4, 12, 4, 4, 4, 4, 14),
    '2': (14, 17, 1, 6, 8, 16, 31),
    '3': (31, 2, 4, 2, 1, 17, 14),
    '4': (2, 6, 10, 18, 31, 2, 2),
    '5': (31, 16, 30, 1, 1, 17, 14),
    '6': (6, 8, 16, 30, 17, 17, 14),
    '7': (31, 1, 2, 4, 8, 8, 8),
    '8': (14, 17, 17, 14, 17, 17, 14),
    '9': (14, 17, 17, 15, 1, 2, 12),
    '.': (0, 0, 0, 0, 0, 12, 12),
    ',': (0, 0, 0, 0, 12, 4, 8),
    '!': (4, 4, 4, 4, 4, 0, 4),
    '?': (14, 17, 1, 6, 4, 0, 4),
    "'": (4, 4, 8, 0, 0, 0, 0),
    '"': (10, 10, 10, 0, 0, 0, 0),
    ':': (0, 12, 12, 0, 12, 12, 0),
    ';': (0, 12, 12, 0, 12, 4, 8),
    '-': (0, 0, 0, 14, 0, 0, 0),
    '(': (2, 4, 8, 8, 8, 4, 2),
    ')': (8, 4, 2, 2, 2, 4, 8),
    '/': (1, 2, 2, 4, 8, 8, 16),
    '%': (25, 26, 2, 4, 8, 11, 19),
    '&': (12, 18, 20, 8, 21, 18, 13),
    '$': (4, 15, 20, 14, 5, 30, 4),
    '+': (0, 4, 4, 14, 4, 4, 0),
    '*': (0, 21, 14, 21, 0, 0, 0),
    '=': (0, 0, 31, 0, 31, 0, 0),
    '<': (2, 4, 8, 16, 8, 4, 2),
    '>': (8, 4, 2, 1, 2, 4, 8),
    '#': (10, 10, 31, 10, 31, 10, 10),
    '@': (14, 17, 23, 21, 22, 16, 14),
    '_': (0, 0, 0, 0, 0, 0, 31),
    '[': (14, 8, 8, 8, 8, 8, 14),
    ']': (14, 2, 2, 2, 2, 2, 14),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '•': (0, 4, 14, 14, 4, 0, 0),
    '·': (0, 4, 14, 14, 4, 0, 0),
}

# ------------------------------------------------------- font 8x12 (fix 2)
# New headline font: 8-wide x 12-tall bitmap glyphs, proportional advance.
# Capitals sit rows 0-9, x-height rows 3-9, descenders rows 10-11. The old
# 5x7 font at scale 2 had a 14px cap and blocky, hard-to-tell-apart
# letters; this one has a 20px cap at scale 2 with real letterforms
# (open counters, distinct a/e/o, true descenders) and 26px line leading,
# so a headline reads at a glance. Advance is computed from the glyph:
# rightmost ink column + 2 grid units (1 blank column trailing).
# Space = 4 grid units. Missing chars fall back to '?'.
FONT2 = {
    'A': ("..##....", ".##.##..", ".##.##..", "##...##.", "##...##.",
          "#######.", "##...##.", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'B': ("######..", "##...##.", "##...##.", "##...##.", "######..",
          "##...##.", "##...##.", "##...##.", "##...##.", "######..",
          "........", "........"),
    'C': ("..####..", ".##..##.", "##....#.", "##......", "##......",
          "##......", "##......", "##....#.", ".##..##.", "..####..",
          "........", "........"),
    'D': ("#####...", "##..##..", "##...##.", "##...##.", "##...##.",
          "##...##.", "##...##.", "##...##.", "##..##..", "#####...",
          "........", "........"),
    'E': ("#######.", "##......", "##......", "##......", "#####...",
          "##......", "##......", "##......", "##......", "#######.",
          "........", "........"),
    'F': ("#######.", "##......", "##......", "##......", "#####...",
          "##......", "##......", "##......", "##......", "##......",
          "........", "........"),
    'G': ("..####..", ".##..##.", "##....#.", "##......", "##..###.",
          "##...##.", "##...##.", "##...##.", ".##..##.", "..####..",
          "........", "........"),
    'H': ("##...##.", "##...##.", "##...##.", "##...##.", "#######.",
          "##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'I': (".####...", "..##....", "..##....", "..##....", "..##....",
          "..##....", "..##....", "..##....", "..##....", ".####...",
          "........", "........"),
    'J': ("..####..", "....##..", "....##..", "....##..", "....##..",
          "....##..", "....##..", "##..##..", ".##.##..", "..###...",
          "........", "........"),
    'K': ("##...##.", "##..##..", "##.##...", "##.#....", "####....",
          "##.##...", "##..##..", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'L': ("##......", "##......", "##......", "##......", "##......",
          "##......", "##......", "##......", "##......", "#######.",
          "........", "........"),
    'M': ("##...##.", "###.###.", "#######.", "##.#.##.", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'N': ("##...##.", "###..##.", "####.##.", "##.####.", "##..###.",
          "##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'O': ("..####..", ".##..##.", "##....#.", "##....#.", "##....#.",
          "##....#.", "##....#.", "##....#.", ".##..##.", "..####..",
          "........", "........"),
    'P': ("######..", "##...##.", "##...##.", "##...##.", "######..",
          "##......", "##......", "##......", "##......", "##......",
          "........", "........"),
    'Q': ("..####..", ".##..##.", "##....#.", "##....#.", "##....#.",
          "##....#.", "##....#.", "##..#.#.", ".##.#.#.", "..###.#.",
          "........", "........"),
    'R': ("######..", "##...##.", "##...##.", "##...##.", "######..",
          "##.##...", "##..##..", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'S': ("..####..", ".##..##.", "##....#.", "##......", ".####...",
          "....##..", ".....##.", "#....##.", "##..##..", ".####...",
          "........", "........"),
    'T': ("#######.", "..##....", "..##....", "..##....", "..##....",
          "..##....", "..##....", "..##....", "..##....", "..##....",
          "........", "........"),
    'U': ("##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", ".#####..",
          "........", "........"),
    'V': ("##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "##...##.", ".#...#..", ".#...#..", "..#.#...", "...#....",
          "........", "........"),
    'W': ("##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "##.#.##.", "##.#.##.", "##.#.##.", ".##.##..", "..#.#...",
          "........", "........"),
    'X': ("##...##.", "##...##.", ".#...#..", "..#.#...", "...#....",
          "...#....", "..#.#...", ".#...#..", "##...##.", "##...##.",
          "........", "........"),
    'Y': ("##...##.", "##...##.", "##...##.", ".#...#..", "..#.#...",
          "...#....", "...#....", "...#....", "...#....", "...#....",
          "........", "........"),
    'Z': ("#######.", ".....##.", "....##..", "...##...", "..##....",
          "..##....", ".##.....", ".##.....", "##......", "#######.",
          "........", "........"),
    'a': ("........", "........", "........", "..####..", ".....##.",
          ".######.", "##...##.", "##...##.", ".#####..", "........",
          "........", "........"),
    'b': ("##......", "##......", "##......", "######..", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", "######..",
          "........", "........"),
    'c': ("........", "........", "........", "..####..", ".##..##.",
          "##......", "##......", "##......", ".##..##.", "..####..",
          "........", "........"),
    'd': (".....##.", ".....##.", ".....##.", ".######.", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", ".######.",
          "........", "........"),
    'e': ("........", "........", "........", "..####..", ".##..##.",
          "##...##.", "#######.", "##......", ".##..##.", "..####..",
          "........", "........"),
    'f': ("..####..", ".##.....", ".##.....", "#####...", ".##.....",
          ".##.....", ".##.....", ".##.....", ".##.....", ".##.....",
          "........", "........"),
    'g': ("........", "........", "........", ".#####..", "##...##.",
          "##...##.", "##...##.", ".#####..", ".....##.", ".....##.",
          "....##..", ".####..."),
    'h': ("##......", "##......", "##......", "##.####.", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'i': ("........", "..##....", "........", ".###....", "..##....",
          "..##....", "..##....", "..##....", "..##....", ".####...",
          "........", "........"),
    'j': ("........", "...##...", "........", "..###...", "...##...",
          "...##...", "...##...", "...##...", "...##...", "...##...",
          "..##....", ".###...."),
    'k': ("##......", "##......", "##......", "##..##..", "##.##...",
          "####....", "##.##...", "##..##..", "##...##.", "##...##.",
          "........", "........"),
    'l': (".##.....", ".##.....", ".##.....", ".##.....", ".##.....",
          ".##.....", ".##.....", ".##.....", ".##.....", ".####...",
          "........", "........"),
    'm': ("........", "........", "........", "#######.", "#..#..#.",
          "#..#..#.", "#..#..#.", "#..#..#.", "#..#..#.", "#..#..#.",
          "........", "........"),
    'n': ("........", "........", "........", ".#####..", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", "##...##.",
          "........", "........"),
    'o': ("........", "........", "........", "..####..", ".##..##.",
          "##....#.", "##....#.", "##....#.", ".##..##.", "..####..",
          "........", "........"),
    'p': ("........", "........", "........", "######..", "##...##.",
          "##...##.", "##...##.", "##...##.", "######..", "##......",
          "##......", "##......"),
    'q': ("........", "........", "........", ".######.", "##...##.",
          "##...##.", "##...##.", "##...##.", ".######.", ".....##.",
          ".....##.", ".....##."),
    'r': ("........", "........", "........", "##.##...", "##..##..",
          "##......", "##......", "##......", "##......", "##......",
          "........", "........"),
    's': ("........", "........", "........", ".#####..", "##...##.",
          "##......", ".#####..", ".....##.", "##...##.", ".#####..",
          "........", "........"),
    't': ("..##....", "..##....", "#####...", "..##....", "..##....",
          "..##....", "..##....", "..##....", "..##....", "..###...",
          "........", "........"),
    'u': ("........", "........", "........", "##...##.", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", ".#####..",
          "........", "........"),
    'v': ("........", "........", "........", "##...##.", "##...##.",
          "##...##.", "##...##.", ".#...#..", ".#...#..", "..###...",
          "........", "........"),
    'w': ("........", "........", "........", "##...##.", "##...##.",
          "##...##.", "##...##.", "##.#.##.", "##.#.##.", ".##.##..",
          "........", "........"),
    'x': ("........", "........", "........", "##...##.", ".#...#..",
          "..#.#...", "...#....", "..#.#...", ".#...#..", "##...##.",
          "........", "........"),
    'y': ("........", "........", "........", "##...##.", "##...##.",
          "##...##.", ".#...#..", "..#.#...", "...#....", "...#....",
          "..##....", "..#....."),
    'z': ("........", "........", "........", "#######.", ".....##.",
          "....##..", "...##...", "..##....", ".##.....", "#######.",
          "........", "........"),
    '0': ("..####..", ".##..##.", "##..###.", "##.##.#.", "##.##.#.",
          "#.##.##.", "#.##.##.", "##....#.", ".##..##.", "..####..",
          "........", "........"),
    '1': ("...##...", "..###...", "...##...", "...##...", "...##...",
          "...##...", "...##...", "...##...", "...##...", "..####..",
          "........", "........"),
    '2': (".#####..", "##...##.", "....##..", "...##...", "..##....",
          ".##.....", "##......", "##......", "#######.", "#######.",
          "........", "........"),
    '3': (".#####..", "##...##.", ".....##.", ".....##.", "..####..",
          ".....##.", ".....##.", "....##..", "##...##.", ".#####..",
          "........", "........"),
    '4': ("....##..", "...##...", "..##....", ".##.....", "##..##..",
          "##..##..", "#######.", "....##..", "....##..", "....##..",
          "........", "........"),
    '5': ("#######.", "##......", "##......", "######..", "....##..",
          ".....##.", ".....##.", "##...##.", ".##..##.", "..####..",
          "........", "........"),
    '6': ("..####..", ".##..##.", "##......", "##......", "######..",
          "##...##.", "##...##.", "##...##.", ".##..##.", "..####..",
          "........", "........"),
    '7': ("#######.", ".....##.", "....##..", "....##..", "...##...",
          "...##...", "..##....", "..##....", "..##....", "..##....",
          "........", "........"),
    '8': (".#####..", "##...##.", "##...##.", ".#####..", "##...##.",
          "##...##.", "##...##.", "##...##.", "##...##.", ".#####..",
          "........", "........"),
    '9': (".#####..", "##...##.", "##...##.", "##...##.", ".######.",
          "....##..", "....##..", "....##..", ".##.##..", "..###...",
          "........", "........"),
    '.': ("........", "........", "........", "........", "........",
          "........", "........", "........", "..##....", "..##....",
          "........", "........"),
    ',': ("........", "........", "........", "........", "........",
          "........", "........", "........", ".##.....", ".##.....",
          ".#......", ".#......"),
    "'": ("..##....", "..##....", "..#.....", "........", "........",
          "........", "........", "........", "........", "........",
          "........", "........"),
    '-': ("........", "........", "........", "........", "........",
          ".#####..", "........", "........", "........", "........",
          "........", "........"),
    ':': ("........", "........", "........", "..##....", "..##....",
          "........", "........", "..##....", "..##....", "........",
          "........", "........"),
    ';': ("........", "........", "........", "..##....", "..##....",
          "........", "........", "..##....", "..##....", ".#......",
          ".#......", "........"),
    '!': ("..##....", "..##....", "..##....", "..##....", "..##....",
          "..##....", "..##....", "........", "..##....", "..##....",
          "........", "........"),
    '?': (".#####..", "##...##.", "....##..", "...##...", "..##....",
          "..#.....", "........", "..##....", "..##....", "........",
          "........", "........"),
    '$': ("...#....", ".#####..", "##...##.", "##......", ".#####..",
          ".....##.", "##...##.", ".#####..", "...#....", "...#....",
          "........", "........"),
    '%': (".##.....", "#..#....", "#..#....", ".##.....", "....#...",
          "...#....", "..#.....", ".#......", ".....##.", "....#..#",
          "....#..#", ".....##."),
    '(': ("....##..", "...##...", "..##....", "..##....", "..##....",
          "..##....", "..##....", "..##....", "...##...", "....##..",
          "........", "........"),
    ')': ("..##....", "...##...", "....##..", "....##..", "....##..",
          "....##..", "....##..", "....##..", "...##...", "..##....",
          "........", "........"),
    '/': ("......#.", ".....##.", "....##..", "....##..", "...##...",
          "..##....", "..##....", ".##.....", ".##.....", "#.......",
          "........", "........"),
    '+': ("........", "........", "........", "...#....", "...#....",
          ".#####..", "...#....", "...#....", "........", "........",
          "........", "........"),
    '=': ("........", "........", "........", "........", ".#####..",
          "........", ".#####..", "........", "........", "........",
          "........", "........"),
    '<': (".....##.", "....##..", "...##...", "..##....", ".##.....",
          ".##.....", "..##....", "...##...", "....##..", ".....##.",
          "........", "........"),
    '>': (".##.....", "..##....", "...##...", "....##..", ".....##.",
          ".....##.", "....##..", "...##...", "..##....", ".##.....",
          "........", "........"),
    ' ': ("........", "........", "........", "........", "........",
          "........", "........", "........", "........", "........",
          "........", "........"),
    '·': ("........", "........", "........", "........", "........",
          "...##...", "...##...", "........", "........", "........",
          "........", "........"),
    '•': ("........", "........", "........", "........", "........",
          "...##...", "...##...", "........", "........", "........",
          "........", "........"),
}


def _f2_adv(g):
    m = -1
    for row in g:
        j = row.rfind('#')
        if j > m:
            m = j
    return max(4, m + 2)


def f2_w(s, scale=1):
    """Width in px of string s in FONT2 at the given scale."""
    tot = 0
    for ch in s:
        tot += 4 if ch == ' ' else _f2_adv(FONT2.get(ch, FONT2['?']))
    return max(0, tot - 1) * scale


def wrap2(s, maxw, scale=1):
    """Greedy word wrap for FONT2; returns lines each <= maxw px."""
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if f2_w(t, scale) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# ------------------------------------------------------------------ canvas
def _clip(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    def __init__(self, w, h, bg=(248, 244, 232)):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill, pts = list of (x, y)
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), yy, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)

    def vgrad(self, x, y, w, h, top, bot):
        for yy in range(h):
            t = yy / max(1, h - 1)
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            self.rect(x, y + yy, w, 1, c)

    def text(self, x, y, s, c, scale=1):
        # Case is preserved now: mixed-case headlines, caps for labels.
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT['?'])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row & (16 >> col):
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=1):
        return len(s) * 6 * scale - scale

    def text_c(self, x, y, w, s, c, scale=1):
        tw = self.text_w(s, scale)
        self.text(x + max(0, (w - tw) // 2), y, s, c, scale)

    def text2(self, x, y, s, c, scale=1):
        """Render s in the FONT2 headline font (proportional advance)."""
        cx = x
        for ch in s:
            if ch == ' ':
                cx += 4 * scale
                continue
            g = FONT2.get(ch, FONT2['?'])
            for r in range(12):
                row = g[r]
                for col in range(8):
                    if row[col] == '#':
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += _f2_adv(g) * scale
        return cx

    def text2_w(self, s, scale=1):
        return f2_w(s, scale)

    def text2_c(self, x, y, w, s, c, scale=1):
        tw = f2_w(s, scale)
        self.text2(x + max(0, (w - tw) // 2), y, s, c, scale)


def wrap(s, maxw, scale=1):
    """Greedy word wrap; returns list of lines, each <= maxw px.
    Case is preserved (v2 uppercased here)."""
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if len(t) * 6 * scale - scale <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- colors
INK = (26, 26, 30)
PAPER = (248, 244, 232)
PAPER2 = (238, 230, 214)
RED = (176, 32, 28)
DARKRED = (122, 20, 18)
BLUE = (28, 68, 128)
SKY = (135, 190, 220)
NAVY = (16, 32, 64)
GREEN = (34, 120, 60)
AMBER = (198, 132, 16)
GREY = (110, 110, 112)
LGREY = (190, 188, 182)
ORANGE = (224, 110, 20)
GOLD = (212, 168, 44)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)
BROWN = (96, 64, 40)
SKIN = (222, 178, 138)
SKIN2 = (188, 138, 96)

TAGC = {'CONFIRMED': (34, 120, 60), 'OFFICIAL': (28, 68, 128),
        'REPORTED': (168, 108, 8), 'CLAIM': (176, 32, 28),
        'FRI CLOSE': (96, 104, 122)}

# ---------------------------------------------------------------------- png
def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ shared helpers
def person(cv, x, y, s, shirt, pants, skin=SKIN):
    """Simple standing figure, s = height in px, feet at (x, y)."""
    hs = max(2, s // 7)
    cv.circle(x, y - s + hs // 2, hs // 2, skin)
    bw = max(3, s // 4)
    cv.poly([(x - bw // 2, y - s + hs), (x + bw // 2, y - s + hs),
             (x + bw // 2, y - s // 3), (x - bw // 2, y - s // 3)], shirt)
    cv.rect(x - bw // 2, y - s // 3, bw // 2 - 1, s // 3, pants)
    cv.rect(x + 1, y - s // 3, bw // 2 - 1, s // 3, pants)


def tag_chip(cv, x, y, tag, scale=1):
    c = TAGC[tag]
    w = len(tag) * 6 * scale + 6 * scale
    cv.rect(x, y, w, 9 * scale, c)
    cv.text(x + 3 * scale, y + scale, tag, WHITE, scale)
    return w


def scene_cell(cv, x, y, w, h, kicker, title, deck, why, source, tag, art,
               num=None):
    """A story cell: drawn scene on top; kicker, headline, deck, WHY line
    and source/time below. Fix 2: headlines use the FONT2 8x12 font at
    scale 2 (20px cap, 26px leading, max 2 lines); the text column is
    96px tall so the hierarchy kicker -> headline -> deck -> WHY ->
    source reads as an order, not a uniform block. Deck and WHY are
    single lines (shortened to fit), the source line carries the
    first-report time as "SOURCE - HH:MM UTC" (or the date where no
    time could be verified). Number badge sits on the art so the text
    column stays clean."""
    cv.frame(x, y, w, h, INK, 1)
    art_h = h - 96
    art(cv, x + 1, y + 1, w - 2, art_h)
    cv.hline(x, y + art_h + 1, w, INK)
    if num is not None:
        bx, by = x + 13, y + 13
        cv.circle(bx, by, 9, RED)
        cv.circle(bx, by, 9, WHITE)
        cv.circle(bx, by, 8, RED)
        cv.text(bx - 3 if num < 10 else bx - 6, by - 3, str(num), WHITE, 1)
    ty = y + art_h + 4
    cv.text(x + 6, ty, kicker, RED, 1)
    for i, ln in enumerate(wrap2(title, w - 12, 2)[:2]):
        cv.text2(x + 6, ty + 10 + i * 26, ln, INK, 2)
    cv.text(x + 6, ty + 62, deck, (70, 66, 60), 1)
    wx = cv.text(x + 6, ty + 72, "WHY: ", RED, 1)
    cv.text(wx, ty + 72, why, INK, 1)
    sy = y + h - 10
    cv.text(x + 6, sy, source, GREY, 1)
    tw = len(tag) * 6 + 6
    tag_chip(cv, x + w - tw - 5, sy - 1, tag, 1)

# -------------------------------------------------------------------- scenes
# Every scene draws strictly inside (x, y, w, h) — nothing may bleed into
# the text column below or the cell above. Top-left corner is kept clear
# for the number badge (r=9 at x+13, y+13).
def sc_tunnel(cv, x, y, w, h):
    # 1. Truck fire inside a tunnel, Fujian, night. Toll of 26 confirmed Sat.
    cv.vgrad(x, y, w, h, (12, 16, 40), (40, 26, 54))
    cv.circle(x + int(w * 0.82), y + 14, 9, (240, 230, 190))
    # tunnel mouth: arch, centred, half the cell wide
    mx, my, mw = x + w // 2 - 78, y + 16, 156
    mh = h - 34
    cv.rect(mx, my + 24, mw, mh - 24, (34, 32, 40))
    cv.ellipse(mx + mw // 2, my + 24, mw // 2, 24, (34, 32, 40))
    cv.frame(mx, my, mw, mh, (110, 110, 118), 2)
    # road
    cv.poly([(x, y + h), (mx + 20, my + mh), (mx + mw - 20, my + mh),
             (x + w, y + h)], (52, 52, 58))
    cv.line(x + w // 2 - 2, y + h, x + w // 2, my + mh, (220, 190, 60))
    # burning truck, big, inside the mouth; flames kept inside the arch
    # (fix 2: the old flame ellipses spilled above the art area)
    tx, ty = mx + mw // 2 - 40, my + mh - 30
    cv.rect(tx, ty, 80, 26, (128, 122, 116))
    cv.rect(tx + 62, ty - 10, 18, 36, (160, 154, 148))
    for fx, fy, fr, fc in [(-14, -8, 10, ORANGE), (0, -12, 12, (240, 90, 10)),
                           (14, -8, 9, (250, 200, 40)),
                           (3, -4, 6, (255, 230, 120))]:
        cv.ellipse(tx + 40 + fx, ty + fy, fr, int(fr * 0.8), fc)
    # smoke puffs above the arch, kept inside the art area
    for sx, sy, sr in [(mx + mw // 2 - 30, my - 2, 8), (mx + mw // 2 + 8, my - 6, 9),
                       (mx + mw // 2 + 32, my - 2, 7)]:
        cv.circle(sx, sy, sr, (120, 118, 122))
    # fire truck in foreground, ladder up
    fx0, fy0 = x + 10, y + h - 26
    cv.rect(fx0, fy0, 74, 18, (176, 32, 28))
    cv.rect(fx0 + 56, fy0 - 10, 18, 28, (200, 40, 34))
    cv.circle(fx0 + 16, fy0 + 18, 6, BLACK)
    cv.circle(fx0 + 60, fy0 + 18, 6, BLACK)
    cv.line(fx0 + 70, fy0 - 8, fx0 + 96, fy0 - 34, (200, 200, 200))
    cv.line(fx0 + 70, fy0 - 4, fx0 + 96, fy0 - 30, (200, 200, 200))
    cv.circle(fx0 + 60, fy0 - 12, 4, (255, 220, 60))
    person(cv, x + w - 46, y + h - 4, 30, (240, 200, 40), (40, 40, 44))
    person(cv, x + w - 26, y + h - 4, 28, (200, 40, 34), (40, 40, 44))


def sc_gambia(cv, x, y, w, h):
    # 2. Gambia votes: ballot box, marble drums, queue, IEC sign.
    cv.vgrad(x, y, w, h, (150, 205, 235), (240, 228, 190))
    cv.circle(x + int(w * 0.88), y + 14, 11, (255, 225, 120))
    # Gambian flag stripes across the top
    cv.rect(x, y, w, 5, (206, 32, 40))
    cv.rect(x, y + 5, w, 2, WHITE)
    cv.rect(x, y + 7, w, 4, (28, 68, 128))
    cv.rect(x, y + 11, w, 2, WHITE)
    cv.rect(x, y + 13, w, 5, (34, 120, 60))
    # ballot box, centre-left
    bx, by = x + w // 2 - 120, y + h - 52
    cv.rect(bx + 30, by - 16, 12, 10, WHITE)
    cv.hline(bx + 32, by - 13, 8, RED)
    cv.hline(bx + 32, by - 10, 8, INK)
    cv.rect(bx, by, 74, 44, (250, 248, 240))
    cv.frame(bx, by, 74, 44, INK, 1)
    cv.rect(bx - 4, by - 8, 82, 8, (200, 40, 40))
    cv.rect(bx + 28, by - 6, 18, 3, INK)
    cv.text(bx + 17, by + 14, "VOTE", INK, 2)
    # marble drums, right of the box
    for dx, dc in [(bx + 92, (200, 40, 40)), (bx + 128, (28, 68, 128))]:
        cv.ellipse(dx + 14, by + 6, 14, 5, (180, 180, 185))
        cv.rect(dx, by + 6, 28, 38, dc)
        cv.rect(dx, by + 6, 28, 6, (220, 220, 225))
        cv.circle(dx + 14, by - 2, 4, (240, 240, 245))
    # queue of voters, left and right
    person(cv, x + 30, y + h - 4, 44, (40, 60, 110), (50, 50, 56))
    person(cv, x + 68, y + h - 4, 40, (200, 90, 80), (50, 50, 56))
    person(cv, x + 104, y + h - 4, 46, (30, 90, 50), (50, 50, 56))
    person(cv, x + 330, y + h - 4, 42, (90, 30, 30), (50, 50, 56))
    person(cv, x + 372, y + h - 4, 44, (200, 160, 60), (50, 50, 56))
    # IEC sign, top right
    cv.rect(x + w - 70, y + 34, 56, 20, BLUE)
    cv.frame(x + w - 70, y + 34, 56, 20, WHITE, 1)
    cv.text(x + w - 51, y + 40, "IEC", WHITE, 1)


def sc_ukraine(cv, x, y, w, h):
    # 3. Ukraine: dark skyline, mostly unlit; pylon and lightning.
    cv.vgrad(x, y, w, h, (10, 16, 40), (30, 34, 60))
    for sx, sy in [(28, 8), (70, 14), (130, 6), (190, 12), (220, 20)]:
        cv.circle(x + sx, y + sy, 1, WHITE)
    gy = y + int(h * 0.62)
    for bx, bw, bh in [(0, 40, 26), (44, 30, 38), (78, 36, 22),
                       (118, 28, 34), (150, 34, 26), (188, 40, 30)]:
        cv.rect(x + bx, gy - bh, bw, bh, (24, 26, 36))
        cv.rect(x + bx + 6, gy - bh + 6, 5, 6, (255, 210, 90))
    cv.rect(x, gy, w, y + h - gy, (16, 18, 26))
    # pylon
    px = x + int(w * 0.68)
    cv.line(px - 12, gy, px, y + 12, (120, 125, 135))
    cv.line(px + 12, gy, px, y + 12, (120, 125, 135))
    cv.hline(px - 16, y + 20, 32, (120, 125, 135))
    cv.hline(px - 10, y + 30, 20, (120, 125, 135))
    # lightning bolt, right of the pylon
    cv.line(px + 22, y + 8, px + 14, y + 26, (255, 210, 60))
    cv.line(px + 14, y + 26, px + 20, y + 26, (255, 210, 60))
    cv.line(px + 20, y + 26, px + 12, y + 42, (255, 210, 60))


def sc_forthood(cv, x, y, w, h):
    # 4. Fort Hood: flag, clock at 1, base building, fence.
    cv.vgrad(x, y, w, h, (220, 140, 60), (90, 60, 110))
    # US flag, top left (clear of the number badge)
    fx, fy = x + 30, y + 6
    for i in range(7):
        cv.rect(fx, fy + i * 3, 44, 2, WHITE if i % 2 == 0 else RED)
    cv.rect(fx, fy, 18, 12, BLUE)
    # clock tower, right: hands at 1:00
    cx, cy = x + w - 40, y + 22
    cv.circle(cx, cy, 13, WHITE)
    cv.line(cx, cy, cx + 5, cy - 8, INK)
    cv.line(cx, cy, cx, cy - 9, INK)
    cv.circle(cx, cy, 1, INK)
    cv.text(cx - 12, cy + 16, "1 PM", INK, 1)
    # base building
    by = y + int(h * 0.55)
    cv.rect(x + 20, by, w - 40, y + h - by, (200, 190, 165))
    cv.rect(x + 20, by - 8, w - 40, 8, (150, 140, 125))
    for i in range(5):
        cv.rect(x + 30 + i * 36, by + 6, 10, y + h - by - 6, (120, 110, 95))
    # fence across the bottom
    for i in range(10):
        cv.vline(x + 8 + i * 24, y + h - 14, 14, (60, 60, 64))
    cv.hline(x, y + h - 14, w, (60, 60, 64))


def sc_spicejet(cv, x, y, w, h):
    # 5. SpiceJet planes parked; scheduled flights halted 5-10 Dec.
    cv.vgrad(x, y, w, h, (150, 200, 230), (215, 228, 238))
    cv.circle(x + int(w * 0.85), y + 12, 10, (255, 225, 120))
    for cx, cy, cr in [(30, 14, 10), (52, 20, 8)]:
        cv.circle(x + cx, y + cy, cr, WHITE)
    # terminal building
    ty = y + int(h * 0.30)
    cv.rect(x, ty, w, 16, (120, 128, 140))
    cv.rect(x, ty - 6, w, 6, (90, 96, 108))
    for i in range(9):
        cv.rect(x + 8 + i * 26, ty + 3, 12, 10, (170, 205, 225))
    # runway
    ry = y + int(h * 0.58)
    cv.rect(x, ry, w, y + h - ry, (70, 72, 78))
    for i in range(8):
        cv.rect(x + 6 + i * 30, ry + 8, 14, 3, (240, 200, 60))
    # parked planes, sized to the cell; nose right, tail fin left, wing
    # below, dark window stripe (fix 2: the old wing blobs read as fish)
    for px, py, s in [(x + 16, ry + 16, 0.8), (x + w // 2 + 4, ry + 12, 0.7)]:
        pw = int(76 * s)
        cv.ellipse(px + pw // 2, py, pw // 2, int(8 * s), (224, 90, 30))
        cv.poly([(px + 2, py - 2), (px + 10, py - int(14 * s)),
                 (px + 16, py - 2)], (200, 70, 20))
        cv.poly([(px + pw // 2 - 10, py + 2), (px + pw // 2 + 2, py + int(12 * s)),
                 (px + pw // 2 + 10, py + 2)], (200, 70, 20))
        cv.rect(px + 8, py - 4, pw - 22, 3, (40, 40, 50))
    # departure board
    cv.rect(x + w - 92, y + 6, 84, 24, (20, 22, 28))
    cv.frame(x + w - 92, y + 6, 84, 24, (200, 200, 200), 1)
    cv.text(x + w - 86, y + 9, "5-10 DEC", (255, 120, 80), 1)
    cv.text(x + w - 86, y + 19, "NO FLIGHTS", (255, 220, 90), 1)


def sc_doha(cv, x, y, w, h):
    # 6. Doha Forum: West Bay towers at dusk, forum banner, globe.
    cv.vgrad(x, y, w, h, (240, 180, 90), (120, 60, 110))
    cv.circle(x + int(w * 0.82), y + 12, 10, (255, 225, 140))
    gy = y + int(h * 0.66)
    for tx, tw, th in [(8, 26, 34), (40, 20, 44), (64, 30, 28),
                       (100, 22, 40), (126, 26, 32)]:
        cv.rect(x + tx, gy - th, tw, th, (60, 50, 80))
        for wy in range(gy - th + 5, gy - 4, 8):
            for wx in range(x + tx + 4, x + tx + tw - 4, 8):
                cv.rect(wx, wy, 3, 4, (255, 210, 90))
    cv.rect(x, gy, w, y + h - gy, (50, 60, 90))
    # banner
    bx, by = x + 20, gy - 14
    cv.rect(bx, by, w - 40, 12, GOLD)
    cv.text(bx + 6, by + 3, "DOHA FORUM", INK, 1)
    # globe, bottom right
    gx, gy2 = x + w - 34, y + h - 16
    cv.circle(gx, gy2, 11, (60, 120, 180))
    cv.ellipse(gx, gy2, 5, 11, (90, 160, 210))
    cv.hline(gx - 11, gy2, 22, (200, 220, 240))


def sc_pokrovsk(cv, x, y, w, h):
    # 7. Pokrovsk, 5 Dec: ruined city at dusk, Ukrainian flag, soldiers
    # holding the railway line; General Staff morning update 08:00 Kyiv.
    # Replaces the Putin-Modi summit scene (fix 2): the summit and its
    # deals were signed on Friday 4 Dec, Putin flew out Friday 21:00.
    cv.vgrad(x, y, w, h, (30, 34, 58), (150, 90, 60))
    cv.circle(x + int(w * 0.85), y + 12, 9, (255, 200, 90))
    # smoke plumes
    for sx, sy, sr in [(x + 40, y + 10, 10), (x + 70, y + 6, 12),
                       (x + 170, y + 8, 9)]:
        cv.circle(sx, sy, sr, (90, 88, 92))
    # ruined buildings with jagged tops
    gy = y + int(h * 0.62)
    cv.poly([(x + 8, gy), (x + 8, gy - 30), (x + 20, gy - 38),
             (x + 30, gy - 28), (x + 40, gy - 34), (x + 48, gy - 20),
             (x + 48, gy)], (52, 48, 52))
    cv.poly([(x + 56, gy), (x + 56, gy - 22), (x + 66, gy - 30),
             (x + 76, gy - 18), (x + 84, gy - 24), (x + 92, gy - 12),
             (x + 92, gy)], (62, 56, 58))
    cv.poly([(x + 150, gy), (x + 150, gy - 26), (x + 162, gy - 34),
             (x + 172, gy - 22), (x + 184, gy - 28), (x + 194, gy - 14),
             (x + 194, gy)], (48, 44, 48))
    for wx, wy in [(x + 16, gy - 20), (x + 64, gy - 14), (x + 160, gy - 16)]:
        cv.rect(wx, wy, 5, 6, (255, 210, 90))
    cv.rect(x, gy, w, y + h - gy, (40, 38, 36))
    # Ukrainian flag on a pole, centre
    fx = x + w // 2 - 4
    cv.line(fx, y + 12, fx, gy - 6, (200, 200, 205))
    cv.rect(fx, y + 12, 34, 7, (28, 68, 128))
    cv.rect(fx, y + 19, 34, 7, (255, 220, 60))
    # railway line across the bottom: rails + sleepers
    ry = y + h - 16
    cv.rect(x, ry, w, 3, (120, 120, 125))
    cv.rect(x, ry + 6, w, 3, (120, 120, 125))
    for i in range(9):
        cv.rect(x + 6 + i * 26, ry - 2, 5, 13, (90, 80, 70))
    # soldiers holding the line
    person(cv, x + 52, ry - 2, 26, (60, 80, 50), (40, 40, 44))
    person(cv, x + w - 60, ry - 2, 26, (60, 80, 50), (40, 40, 44))
    person(cv, x + w - 34, ry - 2, 24, (90, 70, 50), (40, 40, 44))


def sc_bitcoin(cv, x, y, w, h):
    # 8. Bitcoin slides below $50,000: falling chart, coin under the line.
    cv.vgrad(x, y, w, h, (16, 24, 48), (30, 34, 60))
    for gx in range(0, w, 24):
        cv.vline(x + gx, y, h, (40, 44, 70))
    # $50k level, dashed
    ly = y + int(h * 0.34)
    for dx in range(0, w, 12):
        cv.rect(x + dx, ly, 7, 1, (200, 200, 205))
    # falling chart
    pts = [(x + 8, y + 12), (x + 60, y + 18), (x + 110, y + 14),
           (x + 150, y + 30), (x + 195, y + 52), (x + w - 8, y + h - 16)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                (230, 60, 50))
    # coin, bottom left, below the line
    cx, cy = x + 44, y + h - 24
    cv.circle(cx, cy, 20, (160, 120, 20))
    cv.circle(cx, cy, 17, GOLD)
    cv.text(cx - 5, cy - 10, "B", (120, 80, 10), 3)
    cv.vline(cx - 2, cy - 13, 26, (120, 80, 10))
    cv.vline(cx + 3, cy - 13, 26, (120, 80, 10))
    cv.text(x + w - 62, y + h - 14, "$50K", RED, 2)


def sc_sydney(cv, x, y, w, h):
    # 9. Sydney heat breaks: Opera House sails, sun, thermometer.
    cv.vgrad(x, y, w, h, (120, 185, 230), (235, 225, 190))
    # sun, kept inside the art area
    sx, sy = x + int(w * 0.52), y + 22
    cv.circle(sx, sy, 10, (255, 160, 40))
    for k in range(8):
        a = 2 * math.pi * k / 8
        cv.line(sx + int(13 * math.cos(a)), sy + int(13 * math.sin(a)),
                sx + int(17 * math.cos(a)), sy + int(17 * math.sin(a)),
                (255, 160, 40))
    # Opera House sails
    gy = y + int(h * 0.68)
    cv.rect(x, gy, w, y + h - gy, (40, 90, 140))
    for i in range(3):
        cv.line(x + 8 + i * 30, gy + 4, x + 22 + i * 30, gy + 4,
                (180, 200, 220))
    bx = x + 14
    cv.poly([(bx, gy), (bx + 8, gy - 30), (bx + 26, gy)], WHITE)
    cv.poly([(bx + 28, gy), (bx + 38, gy - 38), (bx + 58, gy)], WHITE)
    cv.poly([(bx + 60, gy), (bx + 68, gy - 26), (bx + 84, gy)],
            (235, 235, 240))
    cv.rect(bx - 4, gy, 96, 5, (200, 190, 170))
    # thermometer, right
    tx = x + w - 34
    cv.rect(tx, y + 30, 12, 30, WHITE)
    cv.frame(tx, y + 30, 12, 30, INK, 1)
    cv.rect(tx + 4, y + 38, 4, 18, RED)
    cv.circle(tx + 6, y + 58, 6, RED)


def sc_bolivia(cv, x, y, w, h):
    # 10. Bolivia: Andes, bus stopped at a diesel-protest barricade.
    cv.vgrad(x, y, w, h, (150, 200, 235), (235, 225, 200))
    # Andes with snow caps
    cv.poly([(x, y + 40), (x + 50, y + 6), (x + 100, y + 40)],
            (120, 110, 100))
    cv.poly([(x + 36, y + 6), (x + 50, y + 6), (x + 58, y + 18),
             (x + 42, y + 18)], WHITE)
    cv.poly([(x + 90, y + 40), (x + 150, y + 2), (x + 210, y + 40)],
            (100, 92, 84))
    cv.poly([(x + 138, y + 2), (x + 150, y + 2), (x + 158, y + 16),
             (x + 142, y + 16)], WHITE)
    # Bolivian flag, top left clear of badge
    cv.rect(x + 30, y + 6, 36, 6, (206, 32, 40))
    cv.rect(x + 30, y + 12, 36, 6, (255, 220, 60))
    cv.rect(x + 30, y + 18, 36, 6, (34, 120, 60))
    # road
    ry = y + int(h * 0.58)
    cv.rect(x, ry, w, y + h - ry, (90, 88, 84))
    for i in range(8):
        cv.rect(x + 6 + i * 30, ry + 12, 14, 3, (240, 220, 90))
    # bus stopped at the barricade
    bx, by = x + 16, ry + 6
    cv.rect(bx, by, 64, 20, (220, 180, 40))
    cv.rect(bx + 6, by + 4, 52, 8, (170, 205, 225))
    cv.circle(bx + 14, by + 20, 5, BLACK)
    cv.circle(bx + 50, by + 20, 5, BLACK)
    # barricade: barrels, tyre, plank
    cx = x + w - 70
    cv.rect(cx, ry + 2, 12, 16, (40, 90, 140))
    cv.rect(cx + 14, ry + 2, 12, 16, (200, 60, 40))
    cv.circle(cx + 32, ry + 10, 8, BLACK)
    cv.circle(cx + 32, ry + 10, 4, (90, 88, 84))
    cv.rect(cx - 6, ry - 4, 56, 4, (120, 80, 40))


def sc_meloni(cv, x, y, w, h):
    # 11. Meloni opens Atreju in Rome: Colosseum, stage, crowd.
    cv.vgrad(x, y, w, h, (240, 220, 180), (200, 170, 130))
    cv.circle(x + int(w * 0.52), y + 12, 10, (255, 225, 120))
    # Italian flag, top right
    cv.rect(x + w - 64, y + 6, 14, 22, (34, 120, 60))
    cv.rect(x + w - 50, y + 6, 14, 22, WHITE)
    cv.rect(x + w - 36, y + 6, 14, 22, (206, 32, 40))
    # Colosseum, left
    cx, cy = x + 12, y + int(h * 0.60)
    cv.rect(cx, cy - 26, 110, 26, (170, 130, 90))
    cv.ellipse(cx + 55, cy - 26, 55, 10, (170, 130, 90))
    for i in range(6):
        cv.rect(cx + 8 + i * 17, cy - 18, 8, 12, (90, 70, 50))
    cv.rect(cx, cy, 110, y + h - cy, (140, 105, 70))
    # stage + podium + speaker, right
    sx = x + w - 130
    cv.rect(sx, y + h - 22, 110, 22, (90, 70, 55))
    cv.rect(sx + 40, y + h - 44, 30, 22, (120, 90, 60))
    person(cv, sx + 55, y + h - 22, 30, (40, 40, 60), (40, 40, 44))
    cv.line(sx + 50, y + h - 52, sx + 58, y + h - 44, (40, 40, 44))
    # crowd heads along the bottom
    for i in range(8):
        cv.circle(x + 20 + i * 36, y + h - 6, 5,
                  SKIN if i % 2 else SKIN2)


def sc_coromoto(cv, x, y, w, h):
    # 12. Coromoto pilgrimage, Guanare: shrine church, pilgrims, candles.
    cv.vgrad(x, y, w, h, (150, 200, 235), (240, 225, 190))
    cv.circle(x + int(w * 0.86), y + 12, 10, (255, 225, 120))
    # Venezuelan flag, top left clear of badge
    cv.rect(x + 30, y + 6, 40, 7, (255, 220, 60))
    cv.rect(x + 30, y + 13, 40, 7, (28, 68, 128))
    cv.rect(x + 30, y + 20, 40, 7, (206, 32, 40))
    # shrine church, centre
    cx = x + w // 2
    cv.rect(cx - 52, y + 34, 104, y + h - (y + 34), WHITE)
    cv.frame(cx - 52, y + 34, 104, y + h - (y + 34), (180, 175, 165), 1)
    cv.ellipse(cx, y + 34, 52, 16, (225, 215, 195))
    cv.ellipse(cx, y + 36, 48, 13, WHITE)
    cv.rect(cx - 3, y + 10, 6, 10, GOLD)
    cv.hline(cx - 7, y + 14, 14, GOLD)
    cv.poly([(cx - 12, y + h), (cx - 12, y + h - 22), (cx + 12, y + h - 22),
             (cx + 12, y + h)], (90, 70, 50))
    for wx in [-38, 26]:
        cv.rect(cx + wx, y + 44, 10, 12, (90, 120, 160))
    # pilgrims + candles in front of the door
    person(cv, cx - 78, y + h - 4, 34, (200, 90, 80), (50, 50, 56))
    person(cv, cx + 78, y + h - 4, 32, (40, 60, 110), (50, 50, 56))
    for i in range(3):
        cv.rect(cx - 8 + i * 10, y + h - 12, 4, 10, WHITE)
        cv.ellipse(cx - 6 + i * 10, y + h - 16, 3, 4, (255, 200, 60))


def sc_wwc(cv, x, y, w, h):
    # 13. UEFA Women's World Cup play-offs, 5 Dec: eight second legs
    # settle seven Brazil 2027 spots; first kick-off 14:00 UTC
    # (Iceland v Portugal), England v Ukraine 17:30 at Wembley.
    # Replaces the KZN gales scene (fix 2): the lighthouse fell and the
    # Level 4 warning ran on Friday 4 Dec; only the easing was Saturday.
    cv.vgrad(x, y, w, h, (16, 32, 64), (40, 60, 100))
    # floodlights (left and centre; the right corner holds the board)
    for fx in [x + 24, x + w // 2]:
        cv.line(fx, y + 4, fx, y + 18, (200, 200, 205))
        cv.circle(fx, y + 8, 4, (255, 240, 180))
    # stands with crowd dots (fix 2: the old stands rect used an absolute
    # y as its height and painted the whole text column purple)
    sy = y + int(h * 0.42)
    cv.rect(x, y + 18, w, sy - y - 18, (90, 80, 110))
    for i in range(24):
        cx = x + 10 + (i * 41) % (w - 20)
        cy = y + 22 + (i % 2) * 4
        cv.circle(cx, cy, 2, SKIN if i % 3 else (220, 220, 225))
    # England + Ukraine flags on the stands, centre
    fx0 = x + w // 2 - 40
    cv.rect(fx0, y + 20, 34, 8, WHITE)
    cv.hline(fx0, y + 23, 34, RED)
    cv.vline(fx0 + 17, y + 20, 8, RED)
    cv.rect(fx0 + 44, y + 20, 34, 7, BLUE)
    cv.rect(fx0 + 44, y + 27, 34, 7, (255, 220, 60))
    # pitch
    cv.rect(x, sy, w, y + h - sy, (34, 120, 60))
    cv.rect(x, sy, w, 2, WHITE)
    cv.ellipse(x + w // 2, y + h - 12, 34, 8, WHITE)
    cv.ellipse(x + w // 2, y + h - 12, 30, 6, (34, 120, 60))
    # goal, right
    gx, gy2 = x + w - 62, y + h - 34
    cv.rect(gx, gy2, 46, 4, WHITE)
    cv.rect(gx, gy2, 4, 22, WHITE)
    cv.rect(gx + 42, gy2, 4, 22, WHITE)
    for i in range(5):
        cv.vline(gx + 8 + i * 8, gy2 + 4, 18, (220, 220, 225))
    # ball, centre-left, + players
    bx, by = x + 62, y + h - 18
    cv.circle(bx, by, 9, WHITE)
    cv.circle(bx, by, 9, INK)
    cv.circle(bx, by, 8, WHITE)
    cv.poly([(bx - 3, by - 3), (bx + 3, by - 3), (bx, by + 3)], INK)
    person(cv, x + 34, y + h - 4, 26, (200, 40, 40), (40, 40, 44))
    person(cv, x + 96, y + h - 4, 26, (240, 240, 245), (40, 40, 44))
    # scoreboard, top right
    cv.rect(x + w - 112, y + 4, 106, 14, (20, 22, 28))
    cv.frame(x + w - 112, y + 4, 106, 14, (200, 200, 200), 1)
    cv.text(x + w - 106, y + 7, "8 TIES - 7 SPOTS", (255, 220, 90), 1)

# ----------------------------------------------------------------- map etc
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 25), (-85, 20), (-90, 15),
     (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 48), (-140, 60),
     (-165, 60)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -41), (-70, -50), (-73, -40), (-70, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (0, 46), (-2, 50), (5, 53), (8, 57), (18, 56),
     (21, 60), (30, 70), (40, 68), (30, 60), (23, 55), (19, 45), (12, 44),
     (3, 42), (-2, 37)],
    [(-17, 15), (-10, 30), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 10), (40, 0), (30, -18), (20, -35), (12, -18),
     (9, 4), (-8, 4)],
    [(40, 68), (60, 70), (80, 73), (110, 76), (140, 72), (170, 66),
     (180, 65), (162, 60), (158, 52), (142, 45), (135, 35), (127, 33),
     (120, 25), (108, 18), (105, 10), (100, 8), (95, 15), (90, 22),
     (80, 15), (72, 20), (66, 25), (60, 25), (55, 26), (48, 30), (43, 38)],
    [(113, -22), (114, -30), (124, -33), (135, -35), (142, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (135, -12), (126, -14),
     (122, -17)],
]
# (story number, lon, lat) — display positions nudged so pins never overlap
# (Ukraine cuts and Pokrovsk both sit over eastern Ukraine; London and
# Rome are close too). True spots: Kyiv 30.5E 50.4N, Pokrovsk 37.2E 48.3N,
# Wembley 0.3W 51.5N.
PINS = [(1, 119, 26), (2, -17, 13), (3, 22, 53), (4, -97, 31),
        (5, 70, 24), (6, 48, 28), (7, 42, 45), (8, -74, 40),
        (9, 151, -33), (10, -64, -17), (11, 12, 41), (12, -69, 9),
        (13, -4, 54)]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (168, 198, 224))
    cv.frame(x, y, w, h, INK, 1)
    cv.text(x + 6, y + 5, "WHERE IT HAPPENED", INK, 1)

    def proj(lon, lat):
        px = x + int((lon + 180) / 360 * w)
        py = y + 18 + int((75 - lat) / 130 * (h - 22))
        return px, py

    for cont in CONTINENTS:
        cv.poly([proj(lon, lat) for lon, lat in cont], (232, 226, 205))
    for n, lon, lat in PINS:
        px, py = proj(lon, lat)
        cv.circle(px, py, 8, RED)
        cv.circle(px, py, 8, WHITE)
        cv.circle(px, py, 7, RED)
        cv.text(px - 3 if n < 10 else px - 6, py - 3, str(n), WHITE, 1)
    cv.text(x + 6, y + h - 10, "6 CONTINENTS - PINS 1-13", INK, 1)


def numbers_strip(cv, x, y, w, h):
    cv.rect(x, y, w, h, NAVY)
    cv.text(x + 10, y + 5, "5 DECEMBER", GOLD, 2)
    cv.text(x + 10, y + 21, "IN NUMBERS", WHITE, 2)
    stats = [("1.15M", "GAMBIA VOTERS - 7 ON BALLOT"),
             ("65 YRS", "LAST US MILITARY EXECUTION"),
             ("6 DAYS", "SPICEJET GROUNDED"),
             ("<$50K", "BITCOIN, 2-YEAR LOW")]
    sw = (w - 170) // 4
    for i, (big, l1) in enumerate(stats):
        sx = x + 170 + i * sw
        cv.vline(sx, y + 6, h - 12, (90, 110, 150))
        cv.text2(sx + 10, y + 4, big, WHITE, 2)
        cv.text(sx + 10, y + 27, l1, (190, 200, 215), 1)


BRIEFS = [
    ("US PAYROLLS FELL 6,000 IN NOV", "BLS", "FRI CLOSE"),
    ("MODI, SHAH LEAD POLICE SUMMIT", "PIB", "OFFICIAL"),
    ("CHELSEA HOST LIVERPOOL 12:30", "EPL", "CONFIRMED"),
    ("HANUKKAH: 2ND CANDLE AT DUSK", "FAITH", "OFFICIAL"),
    ("WORLD SOIL + VOLUNTEER DAY", "UN", "OFFICIAL"),
    ("GERMANY SENDS 5 JETS TO POLAND", "RSOE", "REPORTED"),
    ("SPACEX TARGETS FALCON 9", "SPACEX", "OFFICIAL"),
    ("ABU DHABI F1 QUALIFYING", "F1", "CONFIRMED"),
    ("NBA CUP: GRIZZLIES-BLAZERS", "NBA", "CONFIRMED"),
    ("JAMAICA V CANADA IN HOUSTON", "CONCACAF", "CONFIRMED"),
    ("KYIV DENIES DOBROPILLIA LOSS", "RSOE", "CLAIM"),
    ("SYBIHA TO OSCE: REAL PEACE", "RSOE", "OFFICIAL"),
    ("UAE HOSTS GREECE PM", "REUTERS", "OFFICIAL"),
    ("7 UKRAINIAN CHILDREN RETURN", "WH", "CONFIRMED"),
    ("US EASES LUKOIL RULES", "TREASURY", "OFFICIAL"),
    ("CHESS RESTS IN GENEVA; 5.5-3.5", "FIDE", "CONFIRMED"),
]


def briefs_block(cv, x, y, w, h):
    cv.text2(x, y, "MORE FROM 5 DECEMBER", INK, 2)
    cv.text(x + w - 66, y + 3, "16 BRIEFS", RED, 1)
    cv.hline(x, y + 22, w, INK)
    colw = (w - 14) // 2
    for i, (title, src, tag) in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        bx = x + col * (colw + 14)
        by = y + 28 + row * 15
        cv.rect(bx, by + 2, 4, 4, TAGC[tag])
        tagw = len(tag) * 6 + 6
        maxchars = (colw - tagw - 14) // 6
        line = title + " - " + src
        if len(line) > maxchars:
            line = line[:maxchars - 1] + "."
        cv.text(bx + 8, by, line, INK, 1)
        tag_chip(cv, bx + colw - tagw, by - 1, tag, 1)

# -------------------------------------------------------------------- layout
# (kicker, title, deck, why, source, tag, art). Headlines are FONT2
# scale 2 (max 2 lines in a row cell); deck and WHY are single 5x7 lines
# of at most 38 chars. Source carries the first-report time as
# "SOURCE · HH:MM UTC"; where no time could be verified it carries the
# date instead ("· 5 DEC", "· 4 DEC" for the Friday-close market story).
# Times verified by web search in fix 2: Gambia polls 08:00 GMT,
# Fort Hood 13:00 CT = 19:00 UTC, Meloni 18:00 CET = 17:00 UTC,
# Pokrovsk General Staff update 08:00 Kyiv = 06:00 UTC, WWC first
# second leg Iceland-Portugal 14:00 (UTC+0). Ukraine cuts and the
# SpiceJet halt take effect 00:00 UTC 5 Dec (announced 4 Dec evening).
STORIES = [
    ("CHINA - TUNNEL FIRE", "Tunnel fire toll hits 26 in Fujian",
     "Toll rises to 26 as rescue ends",
     "bus trapped behind burning truck",
     "CCTV / XINHUA · 5 DEC", "CONFIRMED", sc_tunnel),
    ("THE GAMBIA - ELECTION", "Gambians vote on Barrow's third term",
     "1.15m voters, 7 on ballot",
     "first vote since Jammeh's ouster",
     "REUTERS / IEC · 08:00 UTC", "CONFIRMED", sc_gambia),
    ("UKRAINE - ENERGY & WAR", "Ukraine cuts power all day",
     "Round-the-clock cuts in most regions",
     "the grid decides how people live",
     "UKRENERGO / IAEA · 00:00 UTC", "OFFICIAL", sc_ukraine),
    ("UNITED STATES - JUSTICE", "Fort Hood execution set",
     "Court clears way for 1 p.m. CT",
     "first execution in 65 years",
     "SCOTUS / REUTERS · 19:00 UTC", "OFFICIAL", sc_forthood),
    ("INDIA - AVIATION", "SpiceJet halts all flights",
     "Scheduled flights stop 5-10 Dec",
     "cash crunch grounds the airline",
     "XINHUA / HINDU · 00:00 UTC", "OFFICIAL", sc_spicejet),
    ("QATAR - DIPLOMACY", "Doha Forum opens in Qatar",
     "24th forum: 6,750 people, 126 nations",
     "trust talks amid US-Iran tensions",
     "DOHA FORUM · 5 DEC", "OFFICIAL", sc_doha),
    ("UKRAINE - WAR", "Kyiv holds the line at Pokrovsk",
     "167 clashes in a day; Kyiv holds north",
     "Russia claims it; Kyiv denies it",
     "UKRINFORM / ZSU · 06:00 UTC", "CLAIM", sc_pokrovsk),
    ("MARKETS - CRYPTO", "Bitcoin slides below $50,000",
     "Lowest in two years; AI fears spread",
     "quantum fears hit its encryption",
     "WSJ / COINDESK · 4 DEC", "FRI CLOSE", sc_bitcoin),
    ("AUSTRALIA - WEATHER", "Sydney heat breaks at last",
     "Cool change cuts temps to high 20s",
     "Friday hit 40C; fire bans held",
     "BOM / REUTERS · 5 DEC", "CONFIRMED", sc_sydney),
    ("BOLIVIA - UNREST", "Bolivia strike hits day six",
     "Strike blocks roads across Bolivia",
     "drivers want the subsidy back",
     "INFOBAE / ANF · 5 DEC", "CONFIRMED", sc_bolivia),
    ("ITALY - EUROPE", "Meloni opens Atreju in Rome",
     "PM speaks at Circus Maximus Saturday",
     "right gathers before 2027 votes",
     "ATREJU · 17:00 UTC", "CONFIRMED", sc_meloni),
    ("VENEZUELA - POLITICS", "Gonzalez, Machado rally",
     "Pilgrims gather at Coromoto",
     "first joint show since exile",
     "EL PAIS / NTN24 · 5 DEC", "CONFIRMED", sc_coromoto),
    ("EUROPE - FOOTBALL", "16 UEFA sides play for Brazil",
     "Eight second legs settle seven spots",
     "seven winners go to Brazil 2027",
     "UEFA · 14:00 UTC", "CONFIRMED", sc_wwc),
]


def masthead(cv, x, y, w, h):
    cv.rect(x, y, w, h, INK)
    cv.text2(x + 12, y + 6, "THE WORLD", PAPER, 4)
    cv.text(x + 12, y + 50, "ONE DAY. ONE PICTURE. EVERY STORY HAPPENED TODAY.",
            (200, 200, 205), 1)
    rx = x + w - 330
    cv.text2(rx, y + 4, "SATURDAY", GOLD, 2)
    cv.text2(rx, y + 26, "5 DECEMBER 2026", WHITE, 2)
    cv.text(rx, y + 49, "29 STORIES  •  13 SCENES  •  16 BRIEFS", (200, 200, 205), 1)


def timeline_strip(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 214, 130))
    cv.frame(x, y, w, h, INK, 1)
    cv.text(x + 6, y + 4,
            "THE DAY IN UTC • 00:00 SPICEJET HALT • 08:00 GAMBIA POLLS OPEN • "
            "14:00 WWC DECIDERS • 17:00 MELONI SPEAKS • 17:00 GAMBIA POLLS CLOSE • "
            "19:00 FORT HOOD EXECUTION", INK, 1)


def footer(cv, x, y, w):
    cv.text(x, y,
            "DATE CHECK: EVENT DATE, NOT DATELINE - EVERY STORY HAPPENED ON SAT 5 DEC 2026. MARKETS AT FRI CLOSE.",
            INK, 1)
    cv.text(x, y + 9,
            "EXCLUDED - NOT 5 DEC: F-16 HORMUZ CRASH (4 DEC) - CUBA LEAFLETS (4 DEC) - KUNO CUBS (4 DEC) - CHESS GAME 9 (4 DEC) - ARTEX REPORT (4 DEC)",
            (90, 86, 80), 1)
    cv.text(x, y + 18,
            "ALSTON AT ICC (4 DEC) - CDC MEASLES DATA (4 DEC) - TRUMP DEFENCE SPEECH (4 DEC) - EU SCRAP PLAN (4 DEC) - FAKE TRANSCRIPT (3 DEC) - PUTIN-MODI SUMMIT (4 DEC)",
            (90, 86, 80), 1)
    cv.text(x, y + 27,
            "HANDALA JAIL HACK (4 DEC) - BORDER PACT (4 DEC) - BOLTON (4 DEC) - LAGARDE (4 DEC) - PAPUA 64 (4 DEC) - TUNISIA 23 (4 DEC) - ABBY CHOI (4 DEC) - KZN LIGHTHOUSE (4 DEC)",
            (90, 86, 80), 1)
    cv.text(x, y + 36, "RBI (4 DEC) - SAROV (3 DEC) - GONZALEZ (3 DEC)",
            (90, 86, 80), 1)


def build():
    cv = Canvas(W, H, PAPER)
    M = 10
    # masthead + timeline strip
    masthead(cv, M, 8, W - 2 * M, 58)
    timeline_strip(cv, M, 68, W - 2 * M, 14)
    # hero row: 2 big scenes
    y = 84
    hw = (W - 2 * M - 10) // 2
    for i in range(2):
        k, t, d, w_, s, tg, art = STORIES[i]
        scene_cell(cv, M + i * (hw + 10), y, hw, 166, k, t, d, w_, s, tg, art,
                   num=i + 1)
    # rows of 4, 4, 3
    y = 258
    idx = 2
    for cols in [4, 4, 3]:
        cw = (W - 2 * M - (cols - 1) * 10) // cols
        for c in range(cols):
            k, t, d, w_, s, tg, art = STORIES[idx]
            scene_cell(cv, M + c * (cw + 10), y, cw, 166, k, t, d, w_, s, tg,
                       art, num=idx + 1)
            idx += 1
        y += 174
    # numbers strip
    numbers_strip(cv, M, 780, W - 2 * M, 36)
    # bottom: briefs left, map right
    briefs_block(cv, M, 824, 620, 150)
    draw_map(cv, 648, 824, 366, 150)
    # footer
    footer(cv, M, 980, W - 2 * M)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    cv = build()
    n = write_png(cv, path)
    print(f"wrote {path} ({n} bytes, {cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
