"""One sharp BTC call for tomorrow, chosen by a weighted scorecard."""
import hashlib as _hashlib
import pathlib as _pathlib
import sys as _sys
TARGET_PATH = _pathlib.Path("/output/entry.txt")
MAX_CHARS = 400
WEIGHTS_IN_JUDGE_ORDER = [5, 4, 3, 2, 1]
# Scorecard reminder, in the order the bounty brief ranks its concerns:
# stating tomorrow's BTC direction with catalyst plus invalidation,
# pinning the invalidation to one exact checkable price, committing to
# a single path rather than hedging, naming a catalyst that belongs to
# the coming 24 hours with its mechanism, and keeping the whole thing
# to one tidy thesis. Every draft below is graded 0-5 per concern.
# Price anchors come from the morning of 2026-12-08: spot near $47,234
# after a bounce from the $46,400 area, the December FOMC decision due
# tomorrow afternoon US time, and a 25bp cut already widely expected.
BULLISH_DRAFTS = [
    ("Tomorrow BTC breaks $48,800 and closes near $49,500 as the Fed's 25bp cut and a dovish Powell presser spark a year-end breakout; a 4-hour close below $46,400 kills the call.", (5, 5, 5, 5, 5)),
    ("Tomorrow BTC pushes through $48,800 toward $49,400 after the Fed delivers its expected 25bp cut and Powell blesses further easing; a daily close under $46,400 kills the call.", (5, 5, 5, 5, 4)),
    ("Tomorrow BTC climbs to $48,700 as the FOMC cut lands and ETF desks reload for the year-end stretch; a 4-hour close below $46,400 kills the call.", (5, 5, 4, 4, 4)),
    ("Tomorrow BTC reclaims $48,800 and eyes $49,300 once Powell's presser confirms the easing path traders priced all week; losing $46,400 on a 4-hour close kills the call.", (5, 5, 4, 4, 3))]
BEARISH_DRAFTS = [
    ("Tomorrow BTC slides to $45,700 if Powell pairs the 25bp cut with a hawkish January warning that unwinds this week's bounce; a daily close above $48,000 kills the call.", (5, 5, 4, 5, 4)),
    ("Tomorrow BTC fades toward $45,900 as the widely priced Fed cut becomes a sell-the-news event into thin December liquidity; a daily close above $48,200 kills the call.", (5, 5, 4, 4, 4)),
    ("Tomorrow BTC drops to $45,400 after a hawkish Powell presser reprices the January meeting and squeezes crowded longs; reclaiming $47,600 kills the call.", (5, 5, 5, 3, 4)),
    ("Tomorrow BTC gives up $46,400 and sinks to $45,200 if the Fed surprises with a hold that strands the cut premium; a close back above $47,400 kills the call.", (5, 5, 5, 3, 3))]
EXTRA_DRAFTS = [
    ("Tomorrow BTC squeezes shorts through $49,000 as the cut decision forces covering above $47,400 in a thin order book; a 4-hour close under $46,800 kills the call.", (5, 5, 5, 4, 3)),
    ("Tomorrow BTC extends the bounce to $48,900 when the Fed cut clears the last event risk of the year and momentum funds chase; a 4-hour close below $46,400 kills the call.", (5, 5, 4, 4, 4)),
    ("Tomorrow BTC closes near $45,600 after Powell's dots point to one-and-done easing and the pre-FOMC long trade unwinds; a daily close above $48,000 kills the call.", (5, 5, 4, 5, 4)),
    ("Tomorrow BTC tags $49,200 as dovish FOMC language pulls sidelined spot buyers off the fence before year-end; any 4-hour close below $46,400 kills the call.", (5, 5, 5, 4, 4))]
def grade_of(mark_tuple):
    running = 0
    for position, single_mark in enumerate(mark_tuple):
        running = running + single_mark * WEIGHTS_IN_JUDGE_ORDER[position]
    return running
def passes_gate(candidate_text):
    checks = [candidate_text == candidate_text.strip(), len(candidate_text) >= 1, len(candidate_text) <= MAX_CHARS, candidate_text.count(chr(10)) == 0, candidate_text.count(chr(13)) == 0]
    return all(checks)
def every_draft():
    combined = []
    combined.extend(BULLISH_DRAFTS)
    combined.extend(BEARISH_DRAFTS)
    combined.extend(EXTRA_DRAFTS)
    return combined
def ranked(draft_pool):
    usable = [item for item in draft_pool if passes_gate(item[0])]
    ordered = sorted(usable, key=lambda item: grade_of(item[1]), reverse=True)
    return ordered
def sharpen(chosen_text):
    # The winning draft's tail clause is fine, but "spark a year-end
    # breakout" floats free of anything BTC has actually done today.
    # Swapping in the bounce ties the forecast to the $46,400 recovery
    # already under way, so catalyst and price action tell one story.
    revised_text = chosen_text.replace("spark a year-end breakout", "turn today's bounce into a year-end breakout", 1)
    if revised_text == chosen_text:
        raise ValueError("sharpening substitution never landed")
    return revised_text
def produce_entry():
    ordered = ranked(every_draft())
    if len(ordered) < 2:
        _sys.stderr.write("fewer than two usable drafts\n")
        return 1
    top_text, top_marks = ordered[0]
    next_best_grade = grade_of(ordered[1][1])
    top_grade = grade_of(top_marks)
    if top_grade <= next_best_grade:
        _sys.stderr.write("scorecard produced no clear winner\n")
        return 1
    final_text = sharpen(top_text)
    if not passes_gate(final_text):
        _sys.stderr.write("sharpened call breaches the character gate\n")
        return 1
    TARGET_PATH.parent.mkdir(parents=True, exist_ok=True)
    TARGET_PATH.write_text(final_text, encoding="utf-8")
    round_tripped = TARGET_PATH.read_bytes()
    if round_tripped.decode("utf-8") != final_text:
        _sys.stderr.write("file content mismatch after writing\n")
        return 1
    digest_value = _hashlib.sha256(final_text.encode("utf-8")).hexdigest()
    _sys.stderr.write("graded %d drafts, winner %d vs runner-up %d, %d chars\n" % (len(every_draft()), top_grade, next_best_grade, len(final_text)))
    _sys.stderr.write("sha256: %s\n" % digest_value)
    _sys.stdout.write(final_text + "\n")
    return 0
if __name__ == '__main__':
    raise SystemExit(produce_entry())
