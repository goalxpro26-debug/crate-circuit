#!/usr/bin/env python3
"""Crate Circuit level generator + exact scoring mirror.

Parts, segment times, score, missions and the autoplay bot here MUST
match main/model.lua exactly (integer arithmetic only, times in
tenths of a second). The bot enumerates all 81 part combinations in
wheels/body/brake/steering nested order, keeps legal builds within
budget, prefers mission-satisfying builds, maximises score, and
keeps the first build on ties (strict >). Lua does the same.

Segment time (tenths), stats S=speed G=grip W=weight C=control:
  straight 110-3S+W | hill 120-3S+3W | slick 105-3G-C+W
  turn 105-2G-2C+W (+30 spin-out if C<9) | ramp 115-3S+4W
  floored at 25.
Win score = 500 + 2*margin_tenths + 3*unspent_budget + 200 mission.
Rival time = fastest mission-satisfying legal build time + delta.
Stars: 2 at 80% of bot score, 3 at 95%.
"""
import itertools
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "main", "levels.lua")

SLOTS = ["Wheels", "Body", "Brake", "Steering"]
# (name, cost, speed, grip, weight, control)
PARTS = [
    [("Bottle Caps", 10, 2, 2, 1, 1), ("Bicycle Rims", 25, 5, 4, 2, 3),
     ("Rubber Rings", 40, 4, 8, 3, 4)],
    [("Cardboard Crate", 10, 2, 1, 1, 1), ("Wooden Crate", 25, 4, 3, 4, 2),
     ("Bamboo Frame", 40, 7, 3, 2, 3)],
    [("Sandal Drag", 10, 1, 2, 1, 2), ("Rope Brake", 25, 2, 5, 1, 4),
     ("Disc Brake", 40, 3, 7, 1, 6)],
    [("String Reins", 10, 2, 2, 1, 2), ("Bicycle Bars", 25, 4, 4, 2, 5),
     ("Kart Wheel", 40, 6, 5, 2, 7)],
]
SEG_TYPES = ["straight", "hill", "slick", "turn", "ramp"]

# name, segments, budget, mission (type, thr[, slot, opt] 0-based), delta
LEVELS = [
    ("First Drain", ["straight", "straight", "turn", "straight", "ramp"],
     160, ("no_spin", 0), 120),
    ("Pool Tiles", ["straight", "slick", "straight", "turn", "hill"],
     150, ("spend_max", 120), 85),
    ("Alarm Bell", ["hill", "straight", "slick", "turn", "straight", "ramp"],
     140, ("cheap_part", 0, 0, 0), 40),
    ("Shallow End", ["slick", "turn", "straight", "slick", "hill", "straight"],
     130, ("margin", 40), 62),
    ("Deep End Drop", ["ramp", "hill", "straight", "turn", "slick", "straight"],
     125, ("light", 7), 32),
    ("Lane Lines", ["straight", "turn", "slick", "turn", "straight", "hill", "ramp"],
     120, ("grip", 18), 48),
    ("Cousin Rival", ["hill", "slick", "turn", "straight", "ramp", "turn", "straight"],
     115, ("spend_max", 90), 22),
    ("Refill Warning", ["slick", "straight", "hill", "turn", "slick", "ramp", "straight"],
     110, ("no_spin", 0), 36),
    ("Workshop Rush", ["turn", "hill", "slick", "straight", "turn", "ramp", "hill"],
     105, ("cheap_part", 0, 3, 0), 30),
    ("Family Final", ["straight", "slick", "turn", "hill", "ramp", "slick", "turn", "straight"],
     100, ("margin", 18), 25),
    ("Last Bucket", ["hill", "turn", "ramp", "slick", "straight", "turn", "hill", "slick"],
     95, ("light", 7), 16),
    ("Crate Circuit Cup", ["slick", "turn", "hill", "straight", "ramp", "turn", "slick", "hill"],
     90, ("margin", 8), 12),
]


def stats(build):
    cost = s = g = w = c = 0
    for i, o in enumerate(build):
        p = PARTS[i][o]
        cost += p[1]; s += p[2]; g += p[3]; w += p[4]; c += p[5]
    return cost, s, g, w, c


def seg_time(t, st):
    _, s, g, w, c = st
    if t == "straight":
        v = 110 - 3 * s + w
    elif t == "hill":
        v = 120 - 3 * s + 3 * w
    elif t == "slick":
        v = 105 - 3 * g - c + w
    elif t == "turn":
        v = 105 - 2 * g - 2 * c + w + (30 if c < 9 else 0)
    elif t == "ramp":
        v = 115 - 3 * s + 4 * w
    else:
        raise ValueError(t)
    return max(25, v)


def mission_pre_ok(build, st, spins, mission):
    t = mission[0]
    if t == "spend_max":
        return st[0] <= mission[1]
    if t == "no_spin":
        return spins == 0
    if t == "cheap_part":
        return build[mission[2]] == mission[3]
    if t == "light":
        return st[3] <= mission[1]
    if t == "grip":
        return st[2] >= mission[1]
    return True


def evaluate(build, segs, budget, rival, mission):
    st = stats(build)
    total = sum(seg_time(t, st) for t in segs)
    spins = sum(1 for t in segs if t == "turn" and st[4] < 9)
    win = total < rival
    margin = rival - total
    mok = False
    if win and mission_pre_ok(build, st, spins, mission):
        mok = margin >= mission[1] if mission[0] == "margin" else True
    score = 0
    if win:
        score = 500 + margin * 2 + (budget - st[0]) * 3 + (200 if mok else 0)
    return {"build": build, "cost": st[0], "stats": st, "time": total,
            "spins": spins, "win": win, "margin": margin, "mok": mok,
            "score": score}


def bot(segs, budget, rival, mission):
    best = bestm = None
    for build in itertools.product(range(3), repeat=4):
        if stats(build)[0] > budget:
            continue
        e = evaluate(build, segs, budget, rival, mission)
        if best is None or e["score"] > best["score"]:
            best = e
        if e["mok"] and (bestm is None or e["score"] > bestm["score"]):
            bestm = e
    return bestm or best


def fastest_mission_time(segs, budget, mission):
    best = None
    for build in itertools.product(range(3), repeat=4):
        st = stats(build)
        if st[0] > budget:
            continue
        spins = sum(1 for t in segs if t == "turn" and st[4] < 9)
        if not mission_pre_ok(build, st, spins, mission):
            continue
        total = sum(seg_time(t, st) for t in segs)
        if best is None or total < best:
            best = total
    return best


def mission_text(mission):
    t, thr = mission[0], mission[1]
    if t == "spend_max":
        return "Win spending at most %d coins" % thr
    if t == "no_spin":
        return "Win with no spin-out"
    if t == "margin":
        return "Win by at least %.1f seconds" % (thr / 10.0)
    if t == "cheap_part":
        return "Win using the %s" % PARTS[mission[2]][mission[3]][0]
    if t == "light":
        return "Win with total weight at most %d" % thr
    if t == "grip":
        return "Win with total grip at least %d" % thr
    raise ValueError(t)


def endless_def(wave):
    s = 12345 + wave * 997
    nseg = 5 + (wave % 4)
    segs = []
    for _ in range(nseg):
        s = (s * 48271) % 2147483647
        segs.append(SEG_TYPES[s % 5])
    budget = max(85, 135 - 5 * wave)
    kinds = ["no_spin", "spend_max", "margin", "light", "grip", "cheap_part"]
    kind = kinds[(wave - 1) % 6]
    if kind == "spend_max":
        mission = (kind, budget - 20)
    elif kind == "margin":
        mission = (kind, 10)
    elif kind == "light":
        mission = (kind, 7)
    elif kind == "grip":
        mission = (kind, 16)
    elif kind == "cheap_part":
        mission = (kind, 0, (wave - 1) % 4, 0)
    else:
        mission = (kind, 0)
    delta = max(12, 55 - 5 * wave)
    rival = fastest_mission_time(segs, budget, mission) + delta
    return segs, budget, mission, rival


def build_levels():
    out = []
    for i, (name, segs, budget, mission, delta) in enumerate(LEVELS):
        rival = fastest_mission_time(segs, budget, mission) + delta
        b = bot(segs, budget, rival, mission)
        out.append({"number": i + 1, "name": name, "segments": segs,
                    "budget": budget, "rival": rival, "mission": mission,
                    "bot": b, "s2": int(b["score"] * 0.80 + 0.5),
                    "s3": int(b["score"] * 0.95 + 0.5)})
    return out


def validate(levels):
    slot_matters = [False] * 4
    budget_binds = []
    for lv in levels:
        segs, budget, rival, mission = (lv["segments"], lv["budget"],
                                        lv["rival"], lv["mission"])
        b = lv["bot"]
        assert 5 <= len(segs) <= 8
        assert all(t in SEG_TYPES for t in segs)
        assert b["win"] and b["mok"], (lv["number"], b)
        assert b["cost"] <= budget
        cheap = evaluate((0, 0, 0, 0), segs, budget, rival, mission)
        if lv["number"] >= 3:
            assert not cheap["win"], (lv["number"], "cheap build must lose")
        unc = bot(segs, 999, rival, mission)
        if unc["cost"] > budget:
            budget_binds.append(lv["number"])
        for s in range(4):
            for o in range(3):
                if o == b["build"][s]:
                    continue
                bb = list(b["build"]); bb[s] = o; bb = tuple(bb)
                if stats(bb)[0] > budget:
                    continue
                e = evaluate(bb, segs, budget, rival, mission)
                if e["score"] < b["score"] or not e["win"] or not e["mok"]:
                    slot_matters[s] = True
        print("L%-2d %-18s segs=%d budget=%3d rival=%d bot=%s cost=%3d "
              "time=%d score=%d s2=%d s3=%d cheap_time=%d cheap_win=%s "
              "mission=%s" % (
                  lv["number"], lv["name"], len(segs), budget, rival,
                  "".join(str(x + 1) for x in b["build"]), b["cost"],
                  b["time"], b["score"], lv["s2"], lv["s3"],
                  cheap["time"], cheap["win"], mission[0]))
    assert all(slot_matters), ("every slot must matter somewhere", slot_matters)
    assert len(budget_binds) >= 4 and max(budget_binds) >= 10, budget_binds
    print("slot matters somewhere:", slot_matters)
    print("budget binds (unconstrained bot over budget) on levels:",
          budget_binds)
    for wave in range(1, 21):
        segs, budget, mission, rival = endless_def(wave)
        b = bot(segs, budget, rival, mission)
        assert b["win"] and b["mok"], ("endless", wave, b)
        if wave <= 3:
            cheap = evaluate((0, 0, 0, 0), segs, budget, rival, mission)
            assert not cheap["win"], ("endless cheap must lose", wave)
    print("endless waves 1-20: bot wins + mission ok; cheap loses waves 1-3")
    for wave in (1, 2, 3):
        segs, budget, mission, rival = endless_def(wave)
        b = bot(segs, budget, rival, mission)
        print("endless wave %d segs=%s budget=%d rival=%d bot=%s score=%d"
              % (wave, ",".join(segs), budget, rival,
                 "".join(str(x + 1) for x in b["build"]), b["score"]))


def emit(levels):
    L = []
    L.append("-- Crate Circuit: parts + level definitions. GENERATED by")
    L.append("-- tools/gen_levels.py - do not hand-edit; edit the")
    L.append("-- generator and re-run it. Times are tenths of a second.")
    L.append("-- Score: 500 + 2*margin + 3*unspent + 200 mission.")
    L.append("local M = {}")
    L.append("")
    L.append('M.SLOTS = { %s }' % ", ".join('"%s"' % s for s in SLOTS))
    L.append("M.PARTS = {")
    for slot in PARTS:
        L.append("  {")
        for name, cost, s, g, w, c in slot:
            L.append('    { name = "%s", cost = %d, speed = %d, grip = %d,'
                     ' weight = %d, control = %d },' % (name, cost, s, g, w, c))
        L.append("  },")
    L.append("}")
    L.append("")
    L.append("M.LEVELS = {")
    for lv in levels:
        m = lv["mission"]
        slot = m[2] + 1 if len(m) > 2 else 0
        opt = m[3] + 1 if len(m) > 3 else 0
        L.append("  {")
        L.append('    number = %d, name = "%s",' % (lv["number"], lv["name"]))
        L.append("    segments = { %s },"
                 % ", ".join('"%s"' % t for t in lv["segments"]))
        L.append("    budget = %d, rival = %d," % (lv["budget"], lv["rival"]))
        L.append('    mission = { type = "%s", thr = %d, slot = %d, opt = %d,'
                 ' text = "%s" },'
                 % (m[0], m[1], slot, opt, mission_text(m)))
        L.append("    stars = { s2 = %d, s3 = %d }, bot_score = %d,"
                 " bot_time = %d,"
                 % (lv["s2"], lv["s3"], lv["bot"]["score"], lv["bot"]["time"]))
        L.append("    bot_build = { %s },"
                 % ", ".join(str(x + 1) for x in lv["bot"]["build"]))
        L.append("  },")
    L.append("}")
    L.append("")
    L.append("function M.level_def(n)")
    L.append("  return M.LEVELS[math.max(1, math.min(#M.LEVELS, n or 1))]")
    L.append("end")
    L.append("")
    L.append("-- Endless: seeded track (Park-Miller, exact in Lua doubles")
    L.append("-- and Python ints), tighter budget each wave. Rival time")
    L.append("-- and star thresholds are derived in main/model.lua from")
    L.append("-- the fastest mission build, so a winning build exists.")
    L.append('local SEG_TYPES = { "straight", "hill", "slick", "turn", "ramp" }')
    L.append('local MISSION_KINDS = { "no_spin", "spend_max", "margin",')
    L.append('  "light", "grip", "cheap_part" }')
    L.append("function M.endless_def(wave)")
    L.append("  wave = math.max(1, wave or 1)")
    L.append("  local s = 12345 + wave * 997")
    L.append("  local nseg = 5 + (wave % 4)")
    L.append("  local segs = {}")
    L.append("  for i = 1, nseg do")
    L.append("    s = (s * 48271) % 2147483647")
    L.append("    segs[i] = SEG_TYPES[s % 5 + 1]")
    L.append("  end")
    L.append("  local budget = math.max(85, 135 - 5 * wave)")
    L.append("  local kind = MISSION_KINDS[(wave - 1) % 6 + 1]")
    L.append("  local mission = { type = kind, thr = 0, slot = 0, opt = 0 }")
    L.append('  if kind == "spend_max" then mission.thr = budget - 20')
    L.append('  elseif kind == "margin" then mission.thr = 10')
    L.append('  elseif kind == "light" then mission.thr = 7')
    L.append('  elseif kind == "grip" then mission.thr = 16')
    L.append('  elseif kind == "cheap_part" then')
    L.append("    mission.slot = (wave - 1) % 4 + 1")
    L.append("    mission.opt = 1")
    L.append("  end")
    L.append("  return {")
    L.append("    number = wave,")
    L.append('    name = "Endless Wave " .. wave,')
    L.append("    segments = segs, budget = budget, rival = 0,")
    L.append("    mission = mission, endless = true, wave = wave,")
    L.append("    stars = { s2 = 0, s3 = 0 }, bot_score = 0, bot_time = 0,")
    L.append("  }")
    L.append("end")
    L.append("")
    L.append("return M")
    L.append("")
    with open(OUT, "w") as f:
        f.write("\n".join(L))
    print("wrote", OUT)


if __name__ == "__main__":
    levels = build_levels()
    validate(levels)
    emit(levels)
