"""+1 Orbit - progression simulator (2026-11-30).

Replays the live formulas from Studio (Rules, RebirthConfig, OrbitProgression, OrbitBattleRules, Weapons,
dummies, PetsConfig, Upgrades) for a typical FREE player (no Robux, no friends, no boosts, no auras) and prints
how long each step of World 1 -> World 2 takes. Numbers here must be kept in sync with Studio by hand.

Player model (assumptions, change below):
  * trains on the best unlocked dummy of the current world + the free auto clicker (3 clicks/s after 5 min)
  * rebirths as soon as the level requirement is met
  * before each rebirth (peak Power) does ONE battle run, going as far as stages clear in <= STAGE_LIMIT s
  * spends Wins: next weapons first, then Power/Wins upgrade nodes, then eggs of the best affordable Wins egg
"""
import math, random, sys, os

import os
random.seed(int(os.environ.get("SEED", "7")))
EGG_CAP = int(os.environ.get("EGGS", "15"))
NO_MUT = os.environ.get("NOMUT") == "1"
STAGE_LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0   # seconds a stage may take before the player gives up
STAGE_WALK = 8.0         # seconds between stages
RUN_OVERHEAD = 20.0      # walk to the gate + exit
AUTOCLICK = 3.0          # free auto clicker clicks/s (unlocks 5 min after join; assumed on all the time)
MAX_HOURS = 60

# ---------------------------------------------------------------- Rules / Progression
MAX_BLADES = 40
def eff_training_hits(n): return (min(n, MAX_BLADES) ** 0.62) * (1 + 0.015 * max(0, n - MAX_BLADES))
def combat_mult(n): return (min(n, MAX_BLADES) ** 0.5) * (1 + 0.02 * max(0, n - MAX_BLADES))
def spread(n): return 0 if n <= 1 else min(0.056 * (n - 1), 0.52)
def cycle(n): s = spread(min(n, MAX_BLADES)); return 0.34 + s + max(0.14, 0.24 - s)
P10 = 75 * 1.25 ** 9; P35 = P10 * 1.36 ** 25; P100 = P35 * 1.28 ** 65
def req_power(l):
    if l <= 10: return 75 * 1.25 ** (l - 1)
    if l <= 35: return P10 * 1.36 ** (l - 10)
    if l <= 100: return P35 * 1.28 ** (l - 35)
    return P100 * 1.20 ** (l - 100)
def req_level(r): return 10 + 5 * r if r <= 10 else 60 + 4 * (r - 10)
def max_orbits(r):
    if r <= 5: return 5 + 4 * r
    if r <= 20: return 25 + 3 * (r - 5)
    return 70 + 2 * (r - 20)
def rebirth_power(r):
    if r == 0: return 1
    raw = (1 + 0.65 * r) * 1.075 ** r
    return round(raw, 1) if raw < 100 else round(raw)
def rebirth_wins(r): return 1 + 0.02 * r

# ---------------------------------------------------------------- dummies (world, required rebirths, multiplier)
DUMMIES = [(1, 0, 1.5), (1, 2, 3), (1, 5, 5), (1, 9, 8), (1, 14, 11), (1, 20, 25), (1, 30, 50), (1, 45, 100), (1, 60, 250),
           (2, 14, 28), (2, 20, 25), (2, 26, 40), (2, 30, 50), (2, 34, 60), (2, 38, 85), (2, 42, 120), (2, 45, 100), (2, 60, 250)]
# World 3 dummies: the 4 Robux-area dummies keep the shared values (Golem x25 R20, Anubis x50 R30, Sphinx x100 R45,
# Pharaoh x250 R60); the 5 rebirth dummies get World 3 values (env W3_DUMMIES="req:mult,req:mult,...")
W3_DUMMIES = [(3, 20, 25), (3, 30, 50), (3, 45, 100), (3, 60, 250)]
for pair in os.environ.get("W3_DUMMIES", "46:150,50:200,54:280,58:380,62:520").split(","):
    q, m = pair.split(":")
    W3_DUMMIES.append((3, int(q), float(m)))
DUMMIES += W3_DUMMIES
# Robux training areas (TrainingAreas.lua): (min multiplier, bonus). Bought areas scale with the player (2026-11-30):
# max(min, best unlocked REBIRTH dummy of the world x (1 + bonus)). Rebirth-unlocked (not bought) = fixed min.
AREAS = {1: (25, 0.25), 2: (50, 0.5), 3: (100, 0.75), 4: (250, 1.0)}
AREA_MULTS = {25, 50, 100, 250}
BOUGHT = [AREAS[int(x)] for x in os.environ.get("ROBUX_AREAS", "").split(",") if x]  # e.g. ROBUX_AREAS="4" or "1,4"
def best_free(world, r):
    return max([m for w, q, m in DUMMIES if w == world and r >= q and m not in AREA_MULTS] or [1.5])
def best_dummy(world, r):
    best = max([m for w, q, m in DUMMIES if w == world and r >= q] or [1.5])
    for mn, bonus in BOUGHT:
        best = max(best, mn, best_free(world, r) * (1 + bonus))
    return best

# ---------------------------------------------------------------- weapons (name, price, training, world)
WEAPONS = [("RustyKnife", 0, 1, 1), ("Karambit", 1, 2, 1), ("TwinDagger", 8, 4, 1), ("HeavyKnife", 35, 9, 1), ("SmallAxe", 150, 20, 1),
           ("Kunai", 600, 44, 1), ("CurvedSaber", 2400, 95, 1), ("FlameOrb", 9000, 200, 1), ("EnergyBlade", 32000, 430, 1),
           ("VoidOrb", 110000, 920, 1), ("EclipseChakram", 420000, 1950, 1), ("ShadowClaw", 1.7e6, 4100, 1), ("FlameScythe", 7e6, 8600, 1),
           ("DesertBlade", 30e6, 24000, 2), ("CobraWhip", 120e6, 65000, 2), ("ScarabTome", 500e6, 175000, 2), ("AnkhStaff", 2e9, 470000, 2),
           ("FalconBow", 9e9, 1.3e6, 2), ("SandHourglass", 40e9, 3.6e6, 2), ("PyramidShard", 180e9, 10e6, 2), ("SunChakram", 800e9, 28e6, 2),
           ("PharaohScepter", 3.5e12, 78e6, 2), ("SandstormScythe", 16e12, 220e6, 2)]
# World 3 ocean weapons (2026-11-30): geometric chain after SandstormScythe. Env: W3W_P0 (first price), W3W_PS (price
# step), W3W_T0 (first +Strength), W3W_TS (strength step). W3W_OFF=1 drops them (World 3 with World 2 gear).
W3_WEAPON_IDS = ["DriftwoodHarpoon", "CoralFang", "BarnacleCrusher", "CursedPirateHook", "NautilusChakram", "UrchinMace",
                 "TidebreakerAnchor", "MantaRayBlade", "JellyfishCore", "SeaSerpentWhip", "AbyssalTrident", "LeviathanFang",
                 "BlackTideSingularity"]
if os.environ.get("W3W_OFF") != "1":
    _p0, _ps = float(os.environ.get("W3W_P0", "1e15")), float(os.environ.get("W3W_PS", "2.6"))
    _t0, _ts = float(os.environ.get("W3W_T0", "400e6")), float(os.environ.get("W3W_TS", "2.0"))
    for _i, _id in enumerate(W3_WEAPON_IDS):
        WEAPONS.append((_id, sig(_p0 * _ps ** _i) if "sig" in dir() else _p0 * _ps ** _i, _t0 * _ts ** _i, 3))

# ---------------------------------------------------------------- stages: (recommended power, reward, total HP)
HPM = [float(x) for x in os.environ.get("HPMULT", "2,4,4").split(",")]   # enemy HP multiplier per world = game (OrbitBattleRules 2026-12-01: World1HPMult 2, World 2/3 HP x4)
def hp(*groups): return sum(n * h for n, h in groups)
W1 = [(10, 1, hp((6, 80))), (55, 3, hp((8, 360))), (450, 10, hp((1, 11000), (9, 2200))), (2200, 22, hp((11, 18500))),
      (12000, 45, hp((12, 120000))), (65000, 95, hp((1, 2.4e6), (7, 540000), (5, 510000))),
      (350000, 220, hp((1, 16e6), (7, 3.1e6), (6, 2.95e6))), (2e6, 450, hp((6, 23e6), (9, 25e6))),
      (12e6, 1000, hp((1, 880e6), (8, 115e6), (7, 105e6))), (75e6, 2200, hp((17, 980e6))),
      (450e6, 4800, hp((1, 31e9), (9, 4.7e9), (8, 4.4e9))), (2.8e9, 10000, hp((1, 270e9), (18, 27e9))),
      (16e9, 22000, hp((1, 1.3e12), (10, 170e9), (9, 185e9))), (85e9, 48000, hp((1, 7.6e12), (6, 980e9), (7, 920e9), (7, 880e9))),
      (450e9, 100000, hp((1, 55e12), (2, 15e12), (20, 3.5e12))), (2.2e12, 180000, hp((14, 35e12), (10, 38e12))),
      (10e12, 360000, hp((1, 1.1e15), (8, 145e12), (8, 130e12), (8, 120e12))),
      (45e12, 850000, hp((1, 21e15), (3, 1.2e15), (12, 480e12), (12, 440e12)))]
BOSS_STAGES = {9, 12, 15, 18}
def sig(n):
    if n <= 0: return 0
    mag = 10 ** math.floor(math.log10(n) - 2)
    return math.floor(n / mag + 0.5) * mag
W2 = []
for i, (rec, rew, tot) in enumerate(W1, 1):
    w2rec = sig(160e12 * (max(1, rec / 10) ** 0.66))
    scale = w2rec / rec
    # boss is ~60% of a boss stage's HP; the rest are normal enemies
    mult = (0.6 * 1.45 + 0.4 * 1.15) if i in BOSS_STAGES else 1.15
    W2.append((w2rec, rew * 4.5e6, tot * scale * mult))
# World 3 (ocean, 2026-11-30): generated from World 1 like World 2 (OrbitBattleRules.World3Balance)
W3_BASE = float(os.environ.get("W3_BASE", "1"))      # stage 1 asks W3_BASE x World 2 stage 18's power
W3_EXP = float(os.environ.get("W3_EXP", "0.80"))     # growth exponent over World 1's curve
W3_REWARD = float(os.environ.get("W3_REWARD", "3"))  # stage 1 pays W3_REWARD x World 2 stage 18's reward
W3 = []
for i, (rec, rew, tot) in enumerate(W1, 1):
    w3rec = sig(sig(W2[-1][0] * W3_BASE) * (max(1, rec / 10) ** W3_EXP))
    scale = w3rec / rec
    mult = (0.6 * 1.45 + 0.4 * 1.15) if i in BOSS_STAGES else 1.15
    W3.append((w3rec, rew * sig(W2[-1][1] * W3_REWARD), tot * scale * mult))

# ---------------------------------------------------------------- upgrades (Power / Wins / Crit nodes, Wins cost)
UPG = [("Power1", "P", 0.15, 50), ("Wins1", "W", 0.10, 75), ("Power2", "P", 0.25, 600), ("Wins2", "W", 0.15, 1200),
       ("Power3", "P", 0.35, 8000), ("Wins3", "W", 0.25, 20000), ("Wins4", "W", 0.40, 650000), ("Power4", "P", 0.50, 810000),
       ("Power5", "P", 0.75, 5e6), ("Power6", "P", 0.15, 50e6), ("Power7", "P", 0.20, 1e9), ("Power8", "P", 0.25, 50e9),
       ("Power9", "P", 0.30, 1e12), ("Wins5", "W", 0.12, 20e6), ("Wins6", "W", 0.16, 500e6), ("Wins7", "W", 0.20, 20e9),
       ("Wins8", "W", 0.25, 500e9),
       ("Crit1", "CD", 0.20, 1800), ("Crit2", "CD", 0.30, 60000), ("Crit3", "CD", 0.45, 1.5e6), ("Crit4", "CD", 0.14, 60e6),
       ("Crit5", "CD", 0.18, 3e9), ("Crit6", "CD", 0.22, 150e9),
       ("CritChance1", "CC", 0.03, 3500), ("CritChance2", "CC", 0.05, 90000), ("CritChance3", "CC", 0.07, 2e6),
       ("CritChance4", "CC", 0.03, 80e6), ("CritChance5", "CC", 0.04, 5e9)]

# ---------------------------------------------------------------- auras bought with Wins (name, price, power); damage = power^0.65
AURAS = [("Basic", 0, 1), ("BlueStorm", 500, 1.5), ("GoldVolt", 2500, 2), ("StaticSurge", 10000, 2.5), ("Angelic", 35000, 3.2),
         ("BlueFlame", 120000, 4), ("Sandstorm", 400000, 5.2), ("Pharaoh", 1.4e6, 6.8), ("SunGod", 5e6, 9.5),
         ("SakuraStorm", 18e6, 12.5), ("SpiritFlame", 65e6, 16), ("HauntedSouls", 220e6, 20), ("ReapersHarvest", 800e6, 25),
         ("Blizzard", 3e9, 31), ("AuroraBorealis", 12e9, 38), ("LunarShield", 50e9, 47), ("Abyss", 200e9, 58),
         ("Magma", 800e9, 72), ("Timebreaker", 3.5e12, 90), ("CelestialDawn", 14e12, 112), ("BloodMoon", 55e12, 140)]
def aura_damage(power): return math.floor(power ** 0.65 * 100 + 0.5) / 100
STREAK = 0.20          # daily-quest streak bonus (max +20%, an engaged player keeps it)
MUTATIONS = [(600, 8), (200, 5), (60, 3), (20, 2)]   # 1-in-N chance, multiplier (rarest checked first)
SHINY = 5              # 4 copies of the same pet fuse into a Shiny (x5 bonus)

# ---------------------------------------------------------------- eggs (price, world, [(mult, weight)])
EGGS = [("NormalEgg", 25, 1, [(1.5, 478), (2, 293), (4, 125), (4.5, 63), (7, 31), (10, 10)]),
        ("ShockEgg", 2500, 1, [(4, 530), (7, 334), (12, 84), (16, 42), (20, 10)]),
        ("SandEgg", 18e6, 2, [(30, 530), (45, 334), (70, 84), (100, 42), (160, 10)]),
        ("PharaohEgg", 6e9, 2, [(150, 530), (250, 334), (400, 84), (650, 42), (1000, 10)])]
# World 3 ocean eggs (2026-11-30, applied in Studio: Coral 1Qa x600-x3250, Abyss 3Qi x3000-x20000): env CORAL_P / ABYSS_P prices, W3PET_K scales every W3 multiplier
_k = float(os.environ.get("W3PET_K", "0.5"))
if os.environ.get("NOW3EGGS") != "1":
    EGGS += [("CoralEgg", float(os.environ.get("CORAL_P", "1e15")), 3,
              [(m * _k, w) for m, w in ((1200, 530), (1800, 334), (2800, 84), (4200, 42), (6500, 10))]),
             ("AbyssEgg", float(os.environ.get("ABYSS_P", "3e18")), 3,
              [(m * _k, w) for m, w in ((6000, 530), (10000, 334), (16000, 84), (26000, 42), (40000, 10))])]

def fmt(n):
    for s, v in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(n) >= v: return f"{n / v:.3g}{s}"
    return f"{n:.3g}"
def hms(t):
    h = int(t // 3600); m = int(t % 3600 // 60)
    return f"{h}h{m:02d}" if h else f"{m}m{int(t % 60):02d}s"

class P: pass
p = P()
p.t = 0.0; p.r = 0; p.wins = 0.0; p.weapon = 0; p.world = 1; p.best = {1: 0, 2: 0, 3: 0}; p.upg = set(); p.aura = 0
p.pets = []            # [kind, base multiplier, shiny, mutation multiplier]
p.discovered = set(); p.echo = 0.0
events = []
def log(msg): events.append((p.t, msg))

def upg_total(kind): return sum(v for n, k, v, c in UPG if k == kind and n in p.upg)
def pet_bonus(pet): return (pet[1] - 1) * (SHINY if pet[2] else 1) * pet[3]
def pet_mult():
    top = sorted((pet_bonus(x) for x in p.pets), reverse=True)[:3]
    return 1 + sum(top) + len(p.discovered) * 0.01
def crit_scale():
    cc = 0.05 + upg_total("CC"); cm = 2 + upg_total("CD")
    return 1 + cc * (cm - 1)
# Evolution chapters (2026-11-30): 24 forms; a form is reachable when max_orbits(rebirths) >= its MinOrbits.
# Each reachable form above the first adds FORM_BONUS Power (additive), env FORM_BONUS (0 = off).
FORM_MIN_ORBITS = [1, 9, 13, 21, 28, 34, 43, 52, 61, 70, 80, 90, 98, 104, 110, 116, 120, 136, 146, 156, 164, 170, 174, 178]
FORM_BONUS = float(os.environ.get("FORM_BONUS", "0.04"))
def forms_reached(r): return sum(1 for m in FORM_MIN_ORBITS if max_orbits(r) >= m)
def form_mult(r): return 1 + FORM_BONUS * (forms_reached(r) - 1)
def train_mult(aura=None, weapon=None, power_upg=None):
    a = AURAS[p.aura if aura is None else aura][2]
    w = WEAPONS[p.weapon if weapon is None else weapon][2]
    u = 1 + (upg_total("P") if power_upg is None else power_upg)
    return w * rebirth_power(p.r) * a * pet_mult() * u * (1 + STREAK) * crit_scale() * form_mult(p.r) * (1 + POTION)

def train_to(level_goal):
    level, progress, power = 1, 0.0, p.echo
    while level < level_goal:
        n = min(level, max_orbits(p.r))
        tm = train_mult()
        rate = best_dummy(p.world, p.r) * tm * eff_training_hits(n) / (cycle(n) / 1.35) + AUTOCLICK * tm
        need = req_power(level) - progress
        p.t += need / rate
        power += need
        progress = 0
        level += 1
    return level, power

# Battle model (2026-12-01): how the real OrbitBattleServer spreads a volley over several enemies, plus the E special.
#   AOE=old  : each target gets full * sqrt(share) (+35% splash) -> the volley total grows ~sqrt(targets) (before 2026-12-01)
#   AOE=new  : each target gets full * share * targets^0.1 (+15% splash)   (applied 2026-12-01)
#   AOE=none : single-target model (the old simulator)
#   SPECIAL=1: the E ability (1.5 volleys every 3 s cooldown) is used on cooldown
# POTION=u : fraction of the time a free x2 Power potion is running (quests / playtime / daily give them)
FRONTIER, SEEN, RATIO = {}, set(), {}   # (world, stage) -> seconds the stage took the FIRST time it was cleared
STAGE_ENEMIES = [6, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 28]
AOE = os.environ.get("AOE", "new")
SPECIAL = os.environ.get("SPECIAL", "1") == "1"
POTION = float(os.environ.get("POTION", "0"))
def aoe_factor(n, enemies):
    t = max(1.0, min(n, enemies) * 0.5)            # about half the stage is alive and in reach on average
    if AOE == "old": return t ** 0.5 * (1 + 0.35 * min(1.0, (t - 1) / 3))
    if AOE == "new": return t ** 0.1 * (1 + 0.15 * min(1.0, (t - 1) / 3))
    return 1.0
def battle(power, level, world):
    stages = W1 if world == 1 else (W2 if world == 2 else W3)
    hpm = HPM[world - 1]
    n = min(level, max_orbits(p.r))
    base = power * aura_damage(AURAS[p.aura][2]) * combat_mult(n)
    t, got, cleared = RUN_OVERHEAD, 0.0, 0
    for i, (rec, rew, tot) in enumerate(stages, 1):
        dps = base * aoe_factor(n, STAGE_ENEMIES[i - 1]) / cycle(n) + (base * 1.5 / 3.0 if SPECIAL else 0)
        ct = tot * hpm / dps
        if ct > STAGE_LIMIT: break
        if (world, i) not in SEEN:
            FRONTIER[(world, i)] = ct
            RATIO[(world, i)] = (power / rec, n, AURAS[p.aura][2], tot / (base * aoe_factor(n, STAGE_ENEMIES[i - 1]) / cycle(n) + (base * 1.5 / 3.0 if SPECIAL else 0)) * power / rec)
        SEEN.add((world, i))
        t += ct + STAGE_WALK
        got += rew
        cleared = i
    p.t += t
    if cleared > p.best[world]:
        p.best[world] = cleared
        log(f"W{world} best stage {cleared}")
    return got * rebirth_wins(p.r) * (1 + upg_total("W")), cleared

def hatch(name, odds):
    tot = sum(w for m, w in odds); x = random.uniform(0, tot)
    for m, w in odds:
        x -= w
        if x <= 0: break
    mut = 1
    for n, mm in MUTATIONS:
        if not NO_MUT and random.random() < 1 / n: mut = mm; break
    p.pets.append([(name, m), m, False, mut]); p.discovered.add((name, m))
    # fuse 4 plain copies of a kind into a Shiny
    same = [x for x in p.pets if x[0] == (name, m) and not x[2]]
    if len(same) >= 4:
        for x in same[:4]: p.pets.remove(x)
        p.pets.append([(name, m), m, True, max(x[3] for x in same[:4])]); p.discovered.add((name, m, "shiny"))
    # keep the inventory small (30 slots): drop the weakest
    if len(p.pets) > 30:
        p.pets.sort(key=pet_bonus); p.pets.pop(0)

def spend():
    # greedy: always buy the affordable thing that raises Power the most per Win (weapon / aura / Power or crit node)
    while True:
        base = train_mult()
        best, best_score = None, 0
        nxt = p.weapon + 1
        if nxt < len(WEAPONS) and WEAPONS[nxt][3] <= p.world and WEAPONS[nxt][1] <= p.wins:
            gain = train_mult(weapon=nxt) / base
            best, best_score = ("weapon", nxt, WEAPONS[nxt][1]), gain
        for i in range(p.aura + 1, len(AURAS)):
            if AURAS[i][1] <= p.wins:
                gain = train_mult(aura=i) / base * (aura_damage(AURAS[i][2]) / aura_damage(AURAS[p.aura][2])) ** 0.25
                if gain > best_score: best, best_score = ("aura", i, AURAS[i][1]), gain
        for name, kind, v, cost in UPG:
            if name in p.upg or cost > p.wins: continue
            if kind == "P": gain = (1 + upg_total("P") + v) / (1 + upg_total("P"))
            elif kind == "W": gain = 1 + v / (1 + upg_total("W")) * 0.6
            elif kind == "CD": gain = (1 + (0.05 + upg_total("CC")) * (1 + upg_total("CD") + v)) / crit_scale()
            else: gain = (1 + (0.05 + upg_total("CC") + v) * (1 + upg_total("CD"))) / crit_scale()
            if gain > best_score: best, best_score = ("upg", name, cost), gain
        if not best or best_score <= 1.0001: break
        kind, what, cost = best
        p.wins -= cost
        if kind == "weapon": p.weapon = what; log(f"buys {WEAPONS[what][0]} ({fmt(cost)} Wins)")
        elif kind == "aura": p.aura = what; log(f"buys aura {AURAS[what][0]} x{AURAS[what][2]} ({fmt(cost)})")
        else: p.upg.add(what)
    # eggs: best affordable egg in reach, up to 15 hatches, with at most 40% of the wins left
    eggs = [e for e in EGGS if e[2] <= p.world and e[1] <= p.wins * 0.4]
    if eggs:
        name, price, _, odds = eggs[-1]
        k = 0
        while k < EGG_CAP and p.wins * 0.4 >= price:
            p.wins -= price; k += 1
            hatch(name, odds)
        if k: log(f"hatches {k}x {name} -> pets x{pet_mult():.3g}")

while p.t < MAX_HOURS * 3600:
    goal = req_level(p.r)
    start = p.t
    level, power = train_to(goal)
    got, cleared = battle(power, level, p.world)
    p.wins += got
    spend()
    took = p.t - start
    p.echo = power * 0.02
    p.r += 1
    tag = "  <-- SLOW" if took > 1800 else ""
    log(f"rebirth {p.r} (lv {goal}, run W{p.world} st{cleared} +{fmt(got)}, {WEAPONS[p.weapon][0]}, aura {AURAS[p.aura][0]}, pets x{pet_mult():.3g}) cycle {hms(took)}{tag}")
    if p.world == 1 and p.best[1] >= 18:
        p.world = 2
        log("*** UNLOCKS WORLD 2 ***")
    if p.world == 2 and p.best[2] >= 18:
        log("*** CLEARS WORLD 2 ***")
        if os.environ.get("STOP_W2") == "1":
            break
        p.world = 3
        log("*** UNLOCKS WORLD 3 ***")
    if p.world == 3 and p.best[3] >= 18:
        log("*** CLEARS WORLD 3 ***")
        break

for t, m in events:
    print(f"{hms(t):>8}  {m}")

if os.environ.get("FRONTIER") == "1":
    for w in (1, 2, 3):
        print("W%d first-clear seconds: " % w + " ".join("%d:%.0f" % (i, FRONTIER[(w, i)]) for i in range(1, 19) if (w, i) in FRONTIER))
        print("W%d power/recommended at first clear: " % w + " ".join("%d:%.1fx" % (i, RATIO[(w, i)][0]) for i in range(1, 19) if (w, i) in RATIO))
        print("W%d seconds AT the recommended power: " % w + " ".join("%d:%.4g" % (i, RATIO[(w, i)][3]) for i in range(1, 19) if (w, i) in RATIO))
