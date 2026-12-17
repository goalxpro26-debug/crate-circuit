# Crate Circuit - spec

Racing. A family in Java builds a crate cart from workshop parts
to race a rival family around a drained public pool before it
refills (alarm clock on the starting block). The build is the
game: choose parts, then watch the race your build earns.

## Core loop

- 12 levels + endless. Each level: a track of 5-8 segments
  (straight, hill, slick, sharp turn, ramp), a parts budget in
  coins, a rival target time, a mission, star thresholds.
- 4 part slots (Wheels, Body, Brake, Steering), 3 options each
  with cost and stats (speed, grip, weight, control). Tap a card
  to fit it; the cart body and wheels change on the track. Total
  cost must fit the budget or RACE is refused with feedback.
- RACE: both carts run segment by segment. Segment time is
  deterministic from segment type and stats (integer tenths):
  straight 110-3S+W, hill 120-3S+3W, slick 105-3G-C+W,
  turn 105-2G-2C+W (+30 spin-out if control < 9),
  ramp 115-3S+4W, floored at 25.
- Win by beating the rival time. Score = 500 + 2 per tenth of
  margin + 3 per unspent coin + 200 mission bonus. Lose screen
  TRY AGAIN returns to the workshop with parts kept. Win panel:
  stars, NEXT LEVEL, REPLAY, MENU.
- Missions rotate: spend cap, no spin-out, win by a margin, win
  using a named cheap part, weight cap, grip floor. Stars at
  80% / 95% of the autoplay bot score.
- Endless: seeded tracks (Park-Miller), budget tightens and the
  rival margin shrinks each wave, 3 failed races end the run,
  NEW RUN restarts. Best waves and best score saved.
- Saved progress (unlocked level, stars, mute, endless best) via
  `sys.get_save_file("crate-circuit", ...)`. Level select screen.
  P/Esc pause, M mute, R restart, Enter primary button. How-to
  overlay. Title: PLAY / LEVELS / ENDLESS / HOW TO PLAY / sound.

## Hidden QA aids (not player features)

- A: autoplay bot. Enumerates all 81 part combinations, picks the
  best legal build (mission-satisfying if possible), fits it and
  races. Wins all 12 levels at the exact score/time predicted by
  `tools/gen_levels.py` (Python mirror of `main/model.lua`).
- U on title: unlock all levels. X: latch bot off while toggled on.

## State reporting

`document.title` =
`CRATE|screen=|level=|phase=|cost=|budget=|score=|time=|rival=|spins=|missionok=|build=|stars=|paused=|muted=|unlocked=|endless=|wave=|fails=|auto=|dbg=`
(times in tenths; build is 4 option digits).

## Layout (1136x640, y up)

Title buttons PLAY (400,268), LEVELS (255,178), ENDLESS (545,178),
HOW TO PLAY (400,106), mute (1030,600). Level grid 4 cols from
(218,460) step (240,150). Play: HUD y616, segment chips y548,
player lane y462, rival lane y408, track x360-980, workshop card
(150,235), RACE (150,52), part cards x540/780/1020, rows
y338/262/186/110. Win NEXT (568,198) REPLAY (568,116) MENU
(568,38). Lose TRY AGAIN (568,276) MENU (568,190). Run-over
NEW RUN (568,264) MENU (568,178). Pause RESUME (568,400).

## Validation (tools/gen_levels.py)

Bot wins every level with mission complete; cheapest-default
build loses levels 3+ (in fact all 12); every slot's choice
matters somewhere; the budget binds (unconstrained bot build is
over budget) on levels 4,5,6,8,9,10,11,12; endless waves 1-20 bot
wins with mission, cheapest build loses waves 1-3.
