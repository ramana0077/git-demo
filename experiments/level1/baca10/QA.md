# Baca v10 QA (6 Dec 2026)

## Clip camera gate (compare.py; redo if median camera speed < 3 px/frame or a still moment > 2.5 s)
| Take | First render | Redo | In the film |
|---|---|---|---|
| H1 | 5.08 PASS | - | first |
| V1 | 1.69 (before the camera-wording rewrite) | 8.50 PASS | redo |
| A1 | 0.91 (before the rewrite) | 3.56 PASS | redo |
| C1 | 4.32 PASS | - | first |
| R1 | 2.84 | 2.86 | redo (owner's pick) |
| M1 | 2.91 | - | first (owner: "looks good") |
| S1 | 1.32 | 2.91 | first (owner: the redo's spinning end looks bad) |
| S3 | 4.52 PASS | - | first |
| D1 | 0.75 | 1.37 | redo (owner's pick) |
| J1 | 2.11 (hat off: prompt said "squeezes his hat") | 3.24 PASS | redo (owner's pick) |

Whole film (compare.py): 123.1 s, 27 cuts, 75 % camera moving, median camera speed 3.04 (v9 1.5, Zelva 3.7-7.0),
p90 29.2 (v9 16.6), longest still 2.1 s (v9 3.5), subject motion 0.33 (v9 0.20, Zelva 0.34-0.82), held frames 1.9 %.

Lip sync: "You're dead, kid!" placed from a mouth check of M1 (qa/M1_mouth.jpg): the boss's shout is open 10.0-12.3 s in the
clip; the line starts at 9.95 s (speech from 10.04 s).

## Fresh-eyes final video review (separate agent, effort max; given only final.srt + 1 fps contact sheets)
28 gaps: 0 high, 7 medium, 21 low.

| # | Sev | Finding | Change |
|---|---|---|---|
| 1 | med | 0:51-0:58 jump from the foreman's death to "next morning... five-dollar fine": who held/fined him, why the friends backed off | Script gap: not changed (needs a script change + re-record; raised with the owner) |
| 2 | med | 1:41-1:47 the 80 men are gone when he walks out; nothing says why | Script gap: raised with the owner |
| 3 | med | 1:02 the unnamed shouting leader can be mistaken for the dead foreman | Script gap: raised with the owner (e.g. "their boss") |
| 4 | low | the door cowboy's shooting is only shown, not said | not changed |
| 5 | low | "a real deputy" has no source | not changed |
| 6 | low | "count of three" never says what they must do | not changed |
| 7 | low | "Then he fires" never says at what | not changed |
| 8 | low | whether he hit anyone in the siege | not changed |
| 9 | low | whose stove/tortillas in the shack | not changed |
| 10 | med | the door's holes came after the door killing: what the door proves | Script gap: raised with the owner |
| 11 | low | time of day jumps (count noon -> red dusk; daylight before "next morning"; door death in day, firing at sunset) | palette per act is deliberate; not changed |
| 12 | med | 0:06-0:12 six silent seconds over an upside-down face (camera above his head) | Picture (H1): raised with the owner; fix = H1 redo with the face upright, or move N02 earlier |
| 13 | low | 0:52-0:54 unreadable dust frames (R1 end) | owner's pick of R1; not changed |
| 14 | low | captions too brief ("behind", "village", "stop", "horse") | FIXED: lone words joined to the group before; every caption >= 0.6 s |
| 15 | low | caption position jumps ("Uno." at top, "Next morning" mid-frame) | kept: the overrides keep captions off the eyes/coins |
| 16 | low | shack interior drawn with plank walls ("the mud won't burn") | not changed |
| 17 | low | dynamite corner intact afterwards | not changed |
| 18 | low | shack/door/landscape differ between shots; court door not the shack door | not changed |
| 19 | low | "nearly four hundred" stated in the hook; hedge only at the end | not changed |
| 20 | med | 1:28 "He lies flat," across Elfego's mouth in a close-up | not changed (close-up fills the frame; caption already at the lowest safe height) |
| 21 | low | 1:37 caption across the boss's moustache | not changed |
| 22 | low | 1:13 caption over the dead cowboy's head | not changed |
| 23 | med | 1:54-1:55 Elfego hatless with curly hair for a moment in court (J1 redo) | owner's pick of J1; raised with the owner |
| 24 | low | Elfego's face alternates between two designs | not changed |
| 25 | low | 0:45 star on the back of his vest | not changed |
| 26 | low | 1:27 brown streak on his forehead | not changed |
| 27 | low | 1:30 revolver loose on the ledge for one shot | not changed |
| 28 | low | hat band appears/disappears | not changed |
