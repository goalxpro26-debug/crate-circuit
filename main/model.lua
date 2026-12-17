-- Crate Circuit: pure game model. A family in Java builds a crate
-- cart from workshop parts and races a rival family around a
-- drained public pool before it refills. The build is the game:
-- fit one part in each of Wheels / Body / Brake / Steering within
-- the coin budget, then watch the race that build earns.
--
-- All arithmetic is integer (times in tenths of a second) and MUST
-- match tools/gen_levels.py exactly, including the autoplay bot:
-- enumerate all 81 combinations in wheels/body/brake/steering
-- nested order, legal builds only, mission-satisfying preferred,
-- maximise score, first build wins ties (strict >).
local levels = require("main.levels")

local M = {}

function M.stats(build)
  local cost, speed, grip, weight, control = 0, 0, 0, 0, 0
  for i = 1, 4 do
    local p = levels.PARTS[i][build[i]]
    cost = cost + p.cost
    speed = speed + p.speed
    grip = grip + p.grip
    weight = weight + p.weight
    control = control + p.control
  end
  return { cost = cost, speed = speed, grip = grip,
           weight = weight, control = control }
end

function M.seg_time(seg, st)
  local v
  if seg == "straight" then
    v = 110 - 3 * st.speed + st.weight
  elseif seg == "hill" then
    v = 120 - 3 * st.speed + 3 * st.weight
  elseif seg == "slick" then
    v = 105 - 3 * st.grip - st.control + st.weight
  elseif seg == "turn" then
    v = 105 - 2 * st.grip - 2 * st.control + st.weight
    if st.control < 9 then v = v + 30 end -- spin-out penalty
  elseif seg == "ramp" then
    v = 115 - 3 * st.speed + 4 * st.weight
  else
    v = 100
  end
  return math.max(25, v)
end

local function mission_pre_ok(build, st, spins, mission)
  local t = mission.type
  if t == "spend_max" then return st.cost <= mission.thr end
  if t == "no_spin" then return spins == 0 end
  if t == "cheap_part" then return build[mission.slot] == mission.opt end
  if t == "light" then return st.weight <= mission.thr end
  if t == "grip" then return st.grip >= mission.thr end
  return true -- margin is checked after the race
end

-- Evaluate a build against a level def. Returns a result table.
function M.evaluate(build, def)
  local st = M.stats(build)
  local times, total, spins = {}, 0, 0
  for i, seg in ipairs(def.segments) do
    times[i] = M.seg_time(seg, st)
    total = total + times[i]
    if seg == "turn" and st.control < 9 then spins = spins + 1 end
  end
  local win = total < def.rival
  local margin = def.rival - total
  local mok = false
  if win and mission_pre_ok(build, st, spins, def.mission) then
    if def.mission.type == "margin" then
      mok = margin >= def.mission.thr
    else
      mok = true
    end
  end
  local score = 0
  if win then
    score = 500 + margin * 2 + (def.budget - st.cost) * 3
      + (mok and 200 or 0)
  end
  return { build = { build[1], build[2], build[3], build[4] },
           cost = st.cost, stats = st, seg_times = times, time = total,
           spins = spins, win = win, margin = margin, mission_ok = mok,
           score = score }
end

-- Autoplay bot: best legal build, mission-satisfying if possible.
function M.bot(def)
  local best, bestm = nil, nil
  for w = 1, 3 do for b = 1, 3 do for br = 1, 3 do for s = 1, 3 do
    local build = { w, b, br, s }
    if M.stats(build).cost <= def.budget then
      local e = M.evaluate(build, def)
      if not best or e.score > best.score then best = e end
      if e.mission_ok and (not bestm or e.score > bestm.score) then
        bestm = e
      end
    end
  end end end end
  return bestm or best
end

local function fastest_mission_time(def)
  local best = nil
  for w = 1, 3 do for b = 1, 3 do for br = 1, 3 do for s = 1, 3 do
    local build = { w, b, br, s }
    local st = M.stats(build)
    if st.cost <= def.budget then
      local total, spins = 0, 0
      for _, seg in ipairs(def.segments) do
        total = total + M.seg_time(seg, st)
        if seg == "turn" and st.control < 9 then spins = spins + 1 end
      end
      if mission_pre_ok(build, st, spins, def.mission) then
        if not best or total < best then best = total end
      end
    end
  end end end end
  return best
end

function M.mission_text(def)
  local m = def.mission
  if m.text then return m.text end
  local t = m.type
  if t == "spend_max" then
    return "Win spending at most " .. m.thr .. " coins"
  elseif t == "no_spin" then
    return "Win with no spin-out"
  elseif t == "margin" then
    return string.format("Win by at least %.1f seconds", m.thr / 10)
  elseif t == "cheap_part" then
    return "Win using the " .. levels.PARTS[m.slot][m.opt].name
  elseif t == "light" then
    return "Win with total weight at most " .. m.thr
  elseif t == "grip" then
    return "Win with total grip at least " .. m.thr
  end
  return ""
end

-- New race state for a level def. Endless defs arrive with rival=0;
-- derive the rival (fastest mission build + shrinking delta) and
-- star thresholds here so a winning build always exists.
function M.new(def, keep_build)
  if def.endless then
    local delta = math.max(12, 55 - 5 * (def.wave or 1))
    def.rival = fastest_mission_time(def) + delta
    local b = M.bot(def)
    def.bot_score = b.score
    def.bot_time = b.time
    def.stars = { s2 = math.floor(b.score * 0.80 + 0.5),
                  s3 = math.floor(b.score * 0.95 + 0.5) }
  end
  local build = { 1, 1, 1, 1 }
  if keep_build then
    for i = 1, 4 do
      build[i] = math.max(1, math.min(3, keep_build[i] or 1))
    end
  end
  return {
    def = def,
    build = build,
    phase = "build", -- build | racing | done
    result = nil,
    events = {},
    last_error = nil,
    race_clock = 0, -- tenths of race time elapsed (animation)
    seg_seen = 0,   -- segments already announced (spin popups)
    bot_timer = 0,
    bot_fitted = false,
    over = false,
    won = false,
    stars = 0,
  }
end

function M.cost(m)
  return M.stats(m.build).cost
end

-- Predicted result if the player raced right now (build screen).
function M.predict(m)
  return M.evaluate(m.build, m.def)
end

function M.fit(m, slot, opt)
  if m.phase ~= "build" then return false end
  if m.build[slot] == opt then
    m.events[#m.events + 1] = "select"
    return true
  end
  m.build[slot] = opt
  m.last_error = nil
  m.events[#m.events + 1] = "fit"
  return true
end

-- Start the race. Refused (with event) when over budget.
function M.race(m)
  if m.phase ~= "build" then return false end
  if M.cost(m) > m.def.budget then
    m.last_error = "budget"
    m.events[#m.events + 1] = "refuse"
    return false, "budget"
  end
  m.result = M.evaluate(m.build, m.def)
  m.phase = "racing"
  m.race_clock = 0
  m.seg_seen = 0
  m.events[#m.events + 1] = "race_start"
  return true
end

function M.stars_for(m, score)
  if score >= m.def.stars.s3 then return 3 end
  if score >= m.def.stars.s2 then return 2 end
  return 1
end

-- Advance the model. dt is frame seconds (may be ~1 at headless
-- frame rates; the race clock is driven by dt, not frame counts).
-- autoplay: bot fits its best build, waits a beat, then races.
function M.update(m, dt, autoplay)
  if m.phase == "build" and autoplay and not m.bot_fitted then
    m.bot_timer = m.bot_timer + dt
    if m.bot_timer >= 0.25 then
      local b = M.bot(m.def)
      m.build = { b.build[1], b.build[2], b.build[3], b.build[4] }
      m.bot_fitted = true
      m.bot_timer = 0
      m.events[#m.events + 1] = "bot_fit"
    end
  elseif m.phase == "build" and autoplay and m.bot_fitted then
    m.bot_timer = m.bot_timer + dt
    if m.bot_timer >= 0.35 then
      M.race(m)
    end
  elseif m.phase == "racing" then
    -- Whole race plays out in a few seconds of game time.
    local total = math.max(m.result.time, m.def.rival)
    local dur = #m.def.segments * 0.6
    m.race_clock = m.race_clock + dt * (total / dur)
    -- Announce segment crossings (spin-out popups + sounds).
    local acc = 0
    for i, t in ipairs(m.result.seg_times) do
      acc = acc + t
      if i > m.seg_seen and m.race_clock >= acc - t then
        m.seg_seen = i
        if m.def.segments[i] == "turn"
            and m.result.stats.control < 9 then
          m.events[#m.events + 1] = "spin"
        else
          m.events[#m.events + 1] = "segment"
        end
      end
    end
    if m.race_clock >= total then
      m.phase = "done"
      m.over = true
      m.won = m.result.win
      m.stars = m.won and M.stars_for(m, m.result.score) or 0
      m.events[#m.events + 1] = m.won and "win" or "lose"
    end
  end
end

-- Cart progress fraction 0..1 at the current race clock.
-- Player uses real cumulative segment times; the rival's segment
-- times are the player's scaled to the rival total, so the finish
-- order on screen always matches the result.
function M.progress(m, rival)
  if m.phase == "build" or not m.result then return 0 end
  local scale = rival and (m.def.rival / m.result.time) or 1
  local acc = 0
  local n = #m.result.seg_times
  for i, t in ipairs(m.result.seg_times) do
    local seg_t = t * scale
    if m.race_clock < acc + seg_t then
      return ((i - 1) + (m.race_clock - acc) / seg_t) / n
    end
    acc = acc + seg_t
  end
  return 1
end

return M
