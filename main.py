# Tomorrow's BTC call, picked by hand and by score.
#
# The brief (make.fun, "BTC Tomorrow: Sharpest Price Call Wins"): a
# program writes one or two sentences predicting tomorrow's BTC price,
# naming the expected move, the single key catalyst behind it, and an
# exact invalidation level where the call is dead. The judge weighs,
# most important first: (1) it is on subject -- tomorrow, BTC, one or
# two sentences, catalyst and invalidation all stated, (2) the
# invalidation is a concrete price or checkable condition, (3) it
# commits to one direction and one price path or target instead of
# hedging, (4) the catalyst is specific to the next 24 hours, a named
# event, flow or level with a stated mechanism, and (5) it reads as one
# coherent thesis, no filler, no restated market recap, no second call
# bolted on. The gate takes 1 to 400 characters.
#
# Market facts used, as of 2026-12-08 morning (checked live before
# writing): BTC $47,234, up 1.38% in 24h, bouncing off the Dec 7 low
# near $46,403 toward an intraday high near $47,418. The Federal
# Reserve announces its December decision tomorrow, Dec 9, at 2pm ET;
# a 25bp cut is widely expected, so the live question is how dovish
# Chair Powell sounds at the press conference. No price or event in
# the candidates below is invented: every level is anchored to those
# observed prices ($46,400 = the Dec 7 low area, $47,400 = today's
# high area, $48,800/$49,500 = the next round-number breakout zone).
#
# First pass: twelve original calls, each marked 0-5 on those five
# measures in the judge's order, weights 5, 4, 3, 2, 1. The highest
# total wins; the second pass (polish) then revises the winner once.
from hashlib import sha256
from sys import argv, stderr, stdout
import os as _os

LIMIT = 400
IMPORTANCE = (5, 4, 3, 2, 1)
OUT = "/output/entry.txt"
SUCCESS = 0
PROBLEM = 1

CANDIDATES = [
    {"line": "Tomorrow BTC breaks $48,800 and closes near $49,500 as the Fed's 25bp cut and a dovish Powell presser unleash the year-end risk bid; a 4-hour close below $46,400 kills the call.",
     "marks": (5, 5, 5, 5, 5)},
    {"line": "Tomorrow BTC fades to $45,800 as the Fed cuts 25bp but Powell's dots signal a January pause, draining the dovish premium priced into this week's bounce; a daily close back above $48,000 kills the call.",
     "marks": (5, 5, 4, 5, 5)},
    {"line": "Tomorrow BTC grinds to $48,600 as post-FOMC clarity pulls sidelined ETF buyers back in after today's 1.4% bounce off $46,400; losing $46,400 on a 4-hour close kills the call.",
     "marks": (5, 5, 4, 4, 4)},
    {"line": "Tomorrow BTC sells the FOMC news down to $45,500: the 25bp cut is fully priced after a week of front-running, and Powell's presser gives dip-buyers no new reason to chase; the call dies on a daily close above $48,500.",
     "marks": (5, 5, 5, 4, 4)},
    {"line": "Tomorrow BTC squeezes to $49,000 as the Fed cut forces shorts crowded below $47,000 to cover into thin year-end liquidity; a 4-hour close under $46,800 voids it.",
     "marks": (5, 5, 5, 4, 4)},
    {"line": "Tomorrow BTC escapes its $46,400\u2013$47,400 range and tags $49,200 once the FOMC statement confirms the cut the market has been pricing since Monday; the call is dead on any 4-hour close back below $46,400.",
     "marks": (5, 5, 5, 4, 4)},
    {"line": "Tomorrow BTC drops to $45,000 as the Fed holds rates and Powell warns cuts are done for now, unwinding the cut premium built into this week's rally; the call dies if BTC reclaims $47,500.",
     "marks": (5, 5, 5, 3, 4)},
    {"line": "Tomorrow BTC extends today's bounce to $48,900: the Fed's widely expected cut removes the last overhang before year-end, and momentum buyers chase the break of $47,400; under $46,400 on a 4-hour close, the call is dead.",
     "marks": (5, 5, 4, 4, 4)},
    {"line": "Tomorrow BTC gives back the bounce to $45,900 as traders sell the FOMC cut they have already bought twice this week; a daily close above $48,000 kills the call.",
     "marks": (5, 5, 4, 3, 4)},
    {"line": "Tomorrow BTC closes near $49,000. The Fed's 25bp cut lands as expected, Powell sounds dovish, and the year-end bid carries BTC through $48,000; a 4-hour close below $46,400 kills the call.",
     "marks": (5, 5, 4, 5, 4)},
    {"line": "Tomorrow BTC closes near $45,600. The Fed cuts, Powell stays hawkish on January, and the crowded long built into this week's bounce unwinds; a daily close above $48,000 kills the call.",
     "marks": (5, 5, 4, 5, 5)},
    {"line": "Tomorrow BTC runs to $49,500 on the Fed's 25bp cut: a dovish Powell turns today's $47,234 bounce into a year-end breakout, and the call is only dead on a 4-hour close below $46,400.",
     "marks": (5, 5, 5, 5, 4)},
]


def tally(marks):
    return sum(weight * mark for weight, mark in zip(IMPORTANCE, marks))


def eligible(line):
    return (
        line == line.strip()
        and 1 <= len(line) <= LIMIT
        and "\n" not in line
        and "\r" not in line
    )


def front_runner(rows):
    leader = None
    leader_total = -1
    second_total = -1
    for row in rows:
        total = tally(row["marks"]) if eligible(row["line"]) else -1
        if total > leader_total:
            second_total = leader_total
            leader_total = total
            leader = row["line"]
        elif total > second_total:
            second_total = total
    return leader, leader_total, second_total


def polish(line):
    # Second pass, real revision of the winning draft. Weaknesses of the
    # draft: "unleash the year-end risk bid" is a generic phrase that
    # could sit in any market note, and it says nothing about the move
    # BTC is already making. Fix: "turn today's bounce into a year-end
    # breakout" ties the catalyst to the observed bounce off $46,400,
    # so the thesis is one continuous story -- bounce, cut, breakout --
    # instead of a generic risk-bid slogan.
    return line.replace(
        "unleash the year-end risk bid",
        "turn today's bounce into a year-end breakout",
        1,
    )


def run_entry():
    if "--list" in argv:
        for row in CANDIDATES:
            mark = "ok" if eligible(row["line"]) else "over the gate"
            print(f"{tally(row['marks']):3d}  {len(row['line']):3d}  {row['line']}  {mark}")
        return SUCCESS
    draft, points, runner_up = front_runner(CANDIDATES)
    if draft is None:
        stderr.write("no eligible line\n")
        return PROBLEM
    if points <= runner_up:
        stderr.write("pick is not decisive\n")
        return PROBLEM
    entry = polish(draft)
    if not eligible(entry):
        stderr.write("polished line fails the gate\n")
        return PROBLEM
    _os.makedirs("/output", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write(entry)
    with open(OUT, "rb") as handle:
        saved = handle.read()
    if saved != entry.encode("utf-8"):
        stderr.write("written bytes differ from the entry\n")
        return PROBLEM
    stderr.write(f"picked from {len(CANDIDATES)} calls, score {points}, {len(entry)} chars\n")
    stderr.write(f"sha256: {sha256(entry.encode('utf-8')).hexdigest()}\n")
    stdout.write(entry + "\n")
    return SUCCESS


if __name__ == "__main__":
    raise SystemExit(run_entry())
