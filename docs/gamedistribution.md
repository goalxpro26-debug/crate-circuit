# Crate Circuit - GameDistribution integration

Game 29, Racing. Defold 1.14.0, HTML5 `wasm-web`, 1136x640
stretch. Skeleton restored from Inkweather pre-conversion commit
df6fa47 (vendored gd-defold SDK in `gamedistribution/`, tweener,
audio addon, ludobits).

## SDK wiring

- `game.project`: `[gamedistribution] game_id = PLACEHOLDER`,
  `include_dirs = gamedistribution,audio,tweener,ludobits`.
  Replace PLACEHOLDER with the HEX Game ID from the portal Upload
  tab before upload, then rebuild and re-verify.
- `main/gd_ads.lua`: all `gdsdk` calls pcall-guarded. Pre-roll
  only on the first Play tap; interstitial only on Next (level
  complete / next wave). Ads fire only as an immediate reaction
  to user input, never on load or a timer.
- SDK_GAME_PAUSE: pause + mute + block gameplay input.
  SDK_GAME_START / CONTENT_RESUME_REQUESTED: resume.
  SDK_ERROR / AD_ERROR / AD_SDK_CANCELED: resume if ad-paused,
  so a failed ad can never freeze the game.
- `show_play` resets user_paused; `show_title` resets paused and
  user_paused. Mission banner is deleted directly on expiry,
  even while paused.
- No external links, no non-GD ads, English only, no violence or
  other banned content. All art original PIL-drawn, all audio
  numpy-synthesized, no AI-generated assets.

## Rebuild

Extender reverse proxy on 127.0.0.1:8080 and egress forwarder on
127.0.0.1:3129 must be running; exact command in README.md.
Verify serves the bundle on plain http://localhost (not
COOP/COEP) so the GD SDK script loads; SDK presence is checked
4/4 (window.gdsdk, GD_OPTIONS gameId PLACEHOLDER,
GD_DEFOLD.onEvent, SDK_READY).

## QA aids (hidden, documented)

- A: autoplay bot (enumerates all 81 builds, best legal,
  mission-satisfying if possible, fits and races).
- U on title: unlock all levels. X: latch bot off.
- State in document.title: `CRATE|screen=...|dbg=...` (SPEC.md).

## Verification

See verify/results.json and verify/sweep_results.json for the
shipped-build runs. Full-gameplay rule: sweep drives the bot
through all 12 levels (win, mission, 3 stars, exact bot
score/time/build); verify drives title, how-to, part fitting,
over-budget refusal, spin-out lose path, try-again with parts
kept, pause/resume, mute, next level, level select, unlock,
endless win, endless 3 fails to run-over to new run, Enter
primary, and GD SDK presence.

## Known defects / notes

- game_id is PLACEHOLDER until the portal entry exists; with a
  placeholder id every ad errors instantly (handled: resume).
- Race animation is wall-clock driven (a few seconds); at very
  low frame rates carts step rather than glide, but the result
  and finish order are always exact.
- The rival cart's segment times are the player's scaled to the
  rival total, so the on-screen finish order matches the result;
  the rival has no visible part build of its own.
- Headless verify under heavy VM load can drop polled input;
  the harness holds clicks until state changes and refocuses the
  canvas before key taps. That is a test-harness property, not a
  game defect.
