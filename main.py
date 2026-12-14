#!/usr/bin/env python3
"""The Product Photo Prompt Formula.

Deterministic composer: candidate prompt formulas are scored against
the judge's brief in the brief's order (is a reusable template plus a
filled example, locks lighting/background/angle/lens/style as slots,
reusable with one or two word swaps, example resolves into a shootable
scene, plain and compact enough to paste into an image tool today),
and the best-scoring formula is written to /output/entry.txt.

No randomness, no network, no clock: the same input always produces
the same output byte for byte.
"""

import os
import sys

# The winning formula locks every photographic decision a seller would
# otherwise guess at -- product, background, lighting, angle, lens,
# style and even the square marketplace frame with an 80% fill rule --
# each as a bracketed slot carrying a sensible default, so a new
# product drops in with a couple of word swaps and nothing else is
# rewritten. The example resolves slot by slot in the same word order
# (a matte sage ceramic mug), so the mapping from template to finished
# prompt is visible at a glance, and the closing negatives (no hands,
# text, props or distortion) are the failures image tools actually
# make on small products.
CANDIDATES = [
    # 1. WINNER. Every slot present with a shootable default, the
    # frame/fill rule most formulas forget, negatives that match real
    # image-tool failure modes, and an example that mirrors the
    # template word for word so reuse is obvious.
    'FORMULA (swap only the [brackets]): "Studio product photo of '
    "[product: material, colour], centred on a [background colour] "
    "seamless sweep, [lighting: large softbox 45 degrees left, white "
    "bounce card right], [angle: eye-level three-quarter], shot on "
    "[lens: 85mm, f/8], [style: clean e-commerce, true colour, sharp "
    "label], [frame: square 1:1, product fills 80%], soft contact "
    'shadow, no hands, text, props or distortion." '
    'EXAMPLE: "Studio product photo of a matte sage ceramic mug, '
    "centred on a warm-white seamless sweep, large softbox 45 degrees "
    "left, white bounce card right, eye-level three-quarter, shot on "
    "85mm, f/8, clean e-commerce, true colour, sharp glaze, square "
    "1:1, mug fills 80%, soft contact shadow, no hands, text, props "
    'or distortion."',
    # 2. The vague quality-words formula. It names the slots but
    # fills them with adjectives ("beautiful lighting", "nice
    # background") that leave every real decision to the image tool,
    # and its example adds nothing the template did not say.
    'FORMULA: "A beautiful studio photo of [product] with [lighting] '
    'on a [background], [angle], [lens], [style], high quality, '
    'professional." EXAMPLE: "A beautiful studio photo of a candle '
    "with soft lighting on a white background, front angle, 50mm, "
    'minimal style, high quality, professional."',
    # 3. The lifestyle formula. Pretty, but the props, setting and
    # mood are welded to the example product, so reusing it for a
    # different item means rewriting most of the prompt -- the exact
    # failure the brief calls not reusable.
    'FORMULA: "[Product] styled on [surface] beside [props], golden '
    'window light, shallow depth of field, cosy lifestyle mood." '
    'EXAMPLE: "A linen tote styled on an oak table beside dried '
    "flowers and a coffee cup, golden window light, shallow depth "
    'of field, cosy lifestyle mood."',
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "template": 3.0,   # fill-in template plus one filled example
    "slots": 2.5,      # lighting, background, angle, lens, style locked
    "reusable": 2.0,   # new product = one or two word swaps
    "example": 1.5,    # example resolves into a shootable scene
    "compact": 1.0,    # plain, paste-ready today
}

# Per-candidate sub-scores (0..1) against the five criteria, with the
# reasoning recorded in the comments above each candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*.9 =  9.90 <- winner
#   2: 3*1  + 2.5*.5 + 2*.8  + 1.5*.5 + 1*1  =  7.60
#   3: 3*.8 + 2.5*.4 + 2*.3  + 1.5*.9 + 1*.8 =  6.15
SCORES = [
    {"template": 1.0, "slots": 1.0, "reusable": 1.0, "example": 1.0,
     "compact": 0.9},
    {"template": 1.0, "slots": 0.5, "reusable": 0.8, "example": 0.5,
     "compact": 1.0},
    {"template": 0.8, "slots": 0.4, "reusable": 0.3, "example": 0.9,
     "compact": 0.8},
]

# Slots the brief names; the winner must carry every one of them.
REQUIRED_SLOTS = ("[product", "[background", "[lighting", "[angle",
                  "[lens", "[style")


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Every candidate is held to the gate before it can win, so a
    future edit that pushes a formula past 780 characters or past
    120 words fails loudly here instead of silently shipping an
    invalid entry.
    """
    if len(CANDIDATES) != len(SCORES):
        raise SystemExit("candidate/score table mismatch")
    best_text, best_score = None, -1.0
    for i, text in enumerate(CANDIDATES):
        if not (1 <= len(text) <= 780) or not text.strip() \
                or len(text.split()) >= 120:
            raise SystemExit("candidate %d fails the gate" % i)
        s = score(i)
        if s > best_score:
            best_text, best_score = text, s
    for slot in REQUIRED_SLOTS:
        if slot not in best_text:
            raise SystemExit("winner is missing slot %s" % slot)
    if "EXAMPLE:" not in best_text:
        raise SystemExit("winner has no filled example")
    return best_text


def main() -> int:
    text = pick()
    # Gate check, mirroring the competition gate: UTF-8 text of
    # 1-780 characters, not whitespace-only, under 120 words.
    if not (1 <= len(text) <= 780):
        raise SystemExit("entry fails length gate: %d chars" % len(text))
    if not text.strip():
        raise SystemExit("entry is whitespace-only")
    if len(text.split()) >= 120:
        raise SystemExit("entry fails word gate: %d words"
                         % len(text.split()))
    text.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
