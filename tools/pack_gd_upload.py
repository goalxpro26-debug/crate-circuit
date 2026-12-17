#!/usr/bin/env python3
"""Crate Circuit (Game 29) - GameDistribution pack.

Writes listing copy into dist/gd-upload/ (description.txt,
description-long.txt, instructions.txt, tags.txt, activation.txt)
and zips the HTML5 bundle as dist/gd-upload/CrateCircuit-gd-upload.zip
(index.html at zip root, verified with testzip). Thumbnails come
from tools/make_thumbnails.py. Zero em dashes and zero en dashes in
all listing copy: asserted by scanning every file written.
Usage: python3 tools/pack_gd_upload.py
"""
import os
import zipfile

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(PROJ, "dist", "gd-upload")
ZIP_OUT = os.path.join(OUT_DIR, "CrateCircuit-gd-upload.zip")

# Portal-verified predefined tags only. NOTE: "racing" does not
# exist in the GD portal tag picker (verified Nov 2026).
TAGS = ["arcade", "physics", "logic", "thinking", "relaxing"]

DESCRIPTION = (
    "The public pool is drained, the alarm clock is ticking, and "
    "your family has one chance to beat the rival family before "
    "the refill. Build a crate cart from workshop parts: wheels, "
    "body, brake and steering, all inside your coin budget. Read "
    "the track, fit the right parts, then watch the race your "
    "build earns. 12 races plus endless waves."
)

DESCRIPTION_LONG = """Crate Circuit is a build-and-race puzzle game set at a drained public pool in Java. The water is gone, the lane lines are dry, and two families have turned the pool floor into a race track. An alarm clock on the starting block counts down to the refill, so every race has to happen now.

The build is the game. Before each race you fit one part in each of four slots: Wheels, Body, Brake and Steering. Bottle caps or rubber rings? A cardboard crate or a bamboo frame? A sandal drag or a disc brake? String reins or a kart wheel? Every part costs coins and changes your speed, grip, weight and control, and the whole cart must fit the level budget.

Then read the track. Straights reward speed. Hills and ramps punish a heavy cart. Slick wet tiles punish low grip. Sharp turns spin you out if your control is too low. The cheapest cart loses, and the most expensive cart rarely fits the budget, so the winning build is a puzzle you solve in the workshop before the race even starts.

Tap RACE and watch your cart and the rival cart run segment by segment around the pool. Win by beating the rival time. Your score grows with your winning margin, the coins you did not spend, and a mission bonus: spend less, avoid spin-outs, win by a margin, stay light, or win using a named cheap part.

Features:
- 12 hand-designed races, from the first drain to the Crate Circuit Cup
- 4 part slots with 3 options each: 81 possible carts per race
- 5 track segment types: straight, hill, slick, sharp turn and ramp
- A mission, star rating and saved progress on every level
- Endless waves: seeded tracks, tighter budgets, faster rivals, three lost races end the run
- Original art drawn in code and synthesized music and sound, made for this game
- Mouse, touch and keyboard controls

Build it. Race it. Beat the refill."""

INSTRUCTIONS = (
    "Read the track segments at the top, then tap part cards to "
    "fit wheels, body, brake and steering inside your coin "
    "budget. Straights want speed, hills and ramps want a light "
    "cart, slick tiles want grip, and sharp turns spin you out "
    "if control is under 9. Tap RACE to run against the rival "
    "cart. Keys: Enter race, P pause, M mute, R restart."
)

ACTIVATION = """GameDistribution activation checklist for Crate Circuit
Title: Crate Circuit
Category: Racing
Sub Type: Javascript
Language: English
Age Group: all five (select every age group)
Intended Target Audience: Male and Female
HTTPS Ready: checked
game_id: PLACEHOLDER in game.project [gamedistribution] - replace
  with the HEX Game ID from the portal Upload tab before upload,
  rebuild, and re-verify. Do NOT use the numeric entry number.
Description: see description.txt (200-500 chars)
Instructions: see instructions.txt (200-500 chars)
Tags (predefined only, verify each in the portal picker):
  arcade, physics, logic, thinking, relaxing
  NOTE: "racing" does not exist in the portal tag picker.
Thumbnails: thumb-512x384.jpg, thumb-512x512.jpg, thumb-200x120.jpg
  (plus 1280x720 and 1280x550 in the same folder)
Upload: CrateCircuit-gd-upload.zip (index.html at zip root)
Before Request Activation:
  1. SAVE on the Edit page before navigating to Assets.
  2. Check HTTPS Ready, open the iframe preview, play a race.
  3. Watch a complete ad in the portal iframe player.
  4. Re-read Age Group and Intended Target Audience from the
     saved edit page (the portal silently drops them) and re-set
     Language English, all five Age Groups, Male and Female.
  5. Request Activation with Automatic publication. If the weekly
     limit of 2 submissions is reached, record the game as ready,
     activation pending reset, and retry next window.
Change Log (v1.0.0): First release. 12 build-and-race levels plus
  endless waves. Build a crate cart from workshop parts and race
  the rival family around a drained pool before it refills.
"""


def check_copy(name, text, lo=None, hi=None):
    assert "\u2014" not in text, name + " contains an em dash"
    assert "\u2013" not in text, name + " contains an en dash"
    if lo is not None:
        assert lo <= len(text) <= hi, \
            "%s is %d chars, need %d-%d" % (name, len(text), lo, hi)
    print(name, len(text), "chars, dash scan clean")


def find_bundle():
    base = os.path.join(PROJ, "dist", "html5")
    candidates = [os.path.join(base, "Crate Circuit"), base]
    if os.path.isdir(base):
        for d in sorted(os.listdir(base)):
            candidates.append(os.path.join(base, d))
    for c in candidates:
        if os.path.exists(os.path.join(c, "index.html")):
            return c
    return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    check_copy("description.txt", DESCRIPTION, 200, 500)
    check_copy("description-long.txt", DESCRIPTION_LONG)
    check_copy("instructions.txt", INSTRUCTIONS, 200, 500)
    check_copy("activation.txt", ACTIVATION)
    files = {
        "description.txt": DESCRIPTION + "\n",
        "description-long.txt": DESCRIPTION_LONG + "\n",
        "instructions.txt": INSTRUCTIONS + "\n",
        "tags.txt": "\n".join(TAGS) + "\n",
        "activation.txt": ACTIVATION,
    }
    for name, text in files.items():
        with open(os.path.join(OUT_DIR, name), "w") as f:
            f.write(text)
        print("wrote", name)
    bundle = find_bundle()
    if not bundle:
        print("no HTML5 bundle found; zip skipped (build first)")
        return
    count = 0
    with zipfile.ZipFile(ZIP_OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, names in os.walk(bundle):
            dirs.sort()
            for name in sorted(names):
                full = os.path.join(root, name)
                arc = os.path.relpath(full, bundle)
                z.write(full, arc)
                count += 1
    with zipfile.ZipFile(ZIP_OUT) as z:
        bad = z.testzip()
        names = z.namelist()
    assert bad is None, "testzip failed on " + str(bad)
    assert "index.html" in names, "index.html not at zip root"
    print("zip", ZIP_OUT, os.path.getsize(ZIP_OUT), "bytes,",
          count, "files, testzip clean, index.html at root")


if __name__ == "__main__":
    main()
