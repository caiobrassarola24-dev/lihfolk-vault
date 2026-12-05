# Capybara with an orange on its head: the validation animal of stud-animal-premium. Copy this file to start.
# ROBLOX space: studs, Y up, ground y = 0, faces -Z, RIGHT side = +X (write the right side, K.sym mirrors it).
# Reference targets (Mine with Brainrots units): 3.5-5.5 studs tall, head = the biggest block (~30 % of height),
# skinny 0.2-stud limbs in 3 segments, one dominant hue on ~80 % of parts, face = flat plate details without studs.
NAME = 'Capybara'
PALETTE = dict(
    C1='93603A',   # main body (dominant hue, saturated warm brown like the reference #CF792D family)
    C2='C9955E',   # snout + belly (lighter tone of the same hue)
    C3='5E331A',   # ears, nose, feet (darker tone)
    OR='FF8A1F',   # the orange (accent, brainrot gag)
    GR='5BAC30',   # leaf (reference green)
    WH='FFFFFF', BK='000000', BR='512F11',   # eyes, pupils, brows/mouth (reference face colours)
)
HRP = dict(pos=(0, 1.55, 0.2), size=0.52)    # HipHeight = 1.55 - 0.26 = 1.29


def build(K):
    P, S, F, FS = K.part, K.sym, K.face, K.face_sym
    # body: one big block + stepped caps (reads rounded from 3/4)
    P('Torso', (1.5, 1.2, 2.3), (0, 1.6, 0.25), 'C1', parent='HumanoidRootPart')
    P('Rump', (1.3, 1.0, 0.35), (0, 1.55, 1.575), 'C1', weld='Torso')
    P('BackCap', (1.2, 0.12, 1.9), (0, 2.26, 0.3), 'C1', weld='Torso')
    P('Belly', (1.2, 0.1, 1.8), (0, 0.97, 0.25), 'C2', weld='Torso')
    S('{s}Haunch', (0.12, 0.7, 0.8), (0.79, 1.55, 1.0), 'C1', weld='Torso')
    # head: the biggest read. Pivot at the neck so nods swing the snout
    P('Head', (1.6, 1.45, 1.5), (0, 2.5, -1.45), 'C1', parent='Torso', pivot=(0, 2.0, -0.8))
    P('Snout', (1.3, 0.72, 0.5), (0, 2.1, -2.4), 'C2', weld='Head')
    P('Nose', (0.7, 0.16, 0.08), (0, 2.36, -2.67), 'C3', weld='Head')
    S('{s}Ear', (0.3, 0.24, 0.14), (0.62, 3.3, -1.0), 'C3', weld='Head')
    # face: flat details 0.02-0.06 proud of the front, no studs (reference: a multi-colour face plate)
    FS('{s}EyeWhite', (0.40, 0.32, 0.04), (0.40, 2.78, -2.215), 'WH')
    FS('{s}Pupil', (0.20, 0.24, 0.03), (0.35, 2.77, -2.24), 'BK')
    FS('{s}Glint', (0.07, 0.07, 0.02), (0.39, 2.84, -2.258), 'WH')
    FS('{s}Brow', (0.46, 0.09, 0.04), (0.42, 3.04, -2.215), 'BR', rot=(0, 0, 8))
    FS('{s}Nostril', (0.12, 0.08, 0.03), (0.18, 2.36, -2.72), 'BK')
    F('MouthLine', (0.05, 0.22, 0.03), (0, 2.18, -2.665), 'BR')
    F('Mouth', (0.5, 0.05, 0.03), (0, 2.05, -2.665), 'BR')
    # the orange: its own joint so it can wobble
    P('Orange', (0.66, 0.58, 0.66), (0, 3.51, -1.4), 'OR', parent='Head', pivot=(0, 3.22, -1.4))
    P('Stem', (0.08, 0.1, 0.08), (0, 3.84, -1.4), 'C3', weld='Orange')
    P('Leaf', (0.34, 0.06, 0.16), (0.16, 3.84, -1.4), 'GR', weld='Orange', rot=(0, 0, 18))
    # legs: 3 skinny segments each (upper -> lower -> foot), pivots at the top of each segment
    for leg, z in (('Front', -0.5), ('Back', 1.05)):
        S('{s}%sUpperLeg' % leg, (0.26, 0.5, 0.26), (0.5, 0.8, z), 'C1', parent='Torso', pivot=(0.5, 1.02, z))
        S('{s}%sLowerLeg' % leg, (0.22, 0.48, 0.22), (0.5, 0.34, z), 'C1', parent='{s}%sUpperLeg' % leg, pivot=(0.5, 0.56, z))
        S('{s}%sFoot' % leg, (0.34, 0.1, 0.42), (0.5, 0.05, z - 0.08), 'C3', parent='{s}%sLowerLeg' % leg, pivot=(0.5, 0.1, z))


# ---- clips (reference: 1 s loops, 3-5 keys, Linear; bob 0.05-0.3 studs, 4-10 deg, legs 25 deg) ----
# r = CFrame.Angles degrees in the joint's rest frame (world axes): +rx tips the front UP, a leg's +rx swings it FORWARD.
UP = {'%s%sUpperLeg' % (s, l): dict(p=(0, 0.05, 0)) for s in ('Right', 'Left') for l in ('Front', 'Back')}


def legs(a):   # trot: diagonal pairs (RightFront + LeftBack) vs (LeftFront + RightBack)
    return {'RightFrontUpperLeg': dict(r=(a, 0, 0)), 'LeftBackUpperLeg': dict(r=(a, 0, 0)),
            'LeftFrontUpperLeg': dict(r=(-a, 0, 0)), 'RightBackUpperLeg': dict(r=(-a, 0, 0)),
            'RightFrontLowerLeg': dict(r=(-0.6 * abs(a) if a < 0 else 0, 0, 0)), 'LeftBackLowerLeg': dict(r=(-0.6 * abs(a) if a < 0 else 0, 0, 0)),
            'LeftFrontLowerLeg': dict(r=(-0.6 * abs(a) if a > 0 else 0, 0, 0)), 'RightBackLowerLeg': dict(r=(-0.6 * abs(a) if a > 0 else 0, 0, 0))}


CLIPS = {
    'Idle': dict(length=1.0, loop=True, priority='Idle', keys=[
        (0.0, {}),
        (0.5, {'Torso': dict(p=(0, -0.05, 0)), **UP, 'Head': dict(r=(-5, 0, 3)), 'Orange': dict(r=(0, 0, -10), p=(0, 0.04, 0))}),
        (1.0, {}),
    ]),
    'Walk': dict(length=1.0, loop=True, priority='Movement', ease='Linear', keys=[
        (0.0, {}),
        (0.25, {**legs(25), 'Torso': dict(p=(0, 0.06, 0)), 'Head': dict(r=(3, 0, -3)), 'Orange': dict(r=(0, 0, 8))}),
        (0.5, {}),
        (0.75, {**legs(-25), 'Torso': dict(p=(0, 0.06, 0)), 'Head': dict(r=(3, 0, 3)), 'Orange': dict(r=(0, 0, -8))}),
        (1.0, {}),
    ]),
    'Munch': dict(length=1.0, loop=True, priority='Action', keys=[   # the "Mining" slot of the reference
        (0.0, {}),
        (0.2, {'Head': dict(r=(-24, 0, 0)), 'Torso': dict(r=(-4, 0, 0))}),
        (0.35, {'Head': dict(r=(-16, 0, 0)), 'Torso': dict(r=(-4, 0, 0)), 'Orange': dict(p=(0, 0.25, 0), r=(0, 0, 12))}),
        (0.5, {'Head': dict(r=(-24, 0, 0)), 'Torso': dict(r=(-4, 0, 0))}),
        (0.8, {'Orange': dict(r=(0, 0, -6))}),
        (1.0, {}),
    ]),
}
PREVIEW = dict(yaw=35, pitch=12, shots=[('Idle', 0.5), ('Walk', 0.25), ('Munch', 0.35)])
