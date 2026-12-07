# Baca v9 vs the Zelva references and our rulebook (6 Dec 2026)

Measured with the same optical-flow tool as the references (`motion.py` -> `compare.py`, every frame), plus 4 fps strips of
matching beats side by side. Zelva 1-3 = the three reference Shorts we measured (western revenge, train fire, market crash).

| Metric | Zelva 1 | Zelva 2 | Zelva 3 | v8 | **v9** | Rulebook |
|---|---|---|---|---|---|---|
| Length (s) | 105.5 | 97.0 | 84.8 | 67.0 | **111.0** | free |
| Hard cuts | 12 | 6 | 7 | 31 | **24** | rare |
| Average take (s) | 8.1 | 13.9 | 10.6 | 2.1 | **4.4** | 6-19 |
| Longest take (s) | 23.0 | 19.9 | 19.0 | 4.8 | **10.1** | |
| Camera moving (% of frames) | 95 | 92 | 90 | 63 | **73** | 75-86+ |
| Median camera speed (px/frame) | 6.6 | 7.0 | 3.7 | 0.9 | **1.5** | |
| Fast moves, 90th pct (px/frame) | 50.7 | 51.4 | 29.8 | 5.4 | **16.6** | whips 0.25-0.6 s |
| Longest still moment (s) | 0.5 | 0.4 | 1.5 | 1.8 | **3.5** | <= 2.5 |
| Character motion on their own (median) | 0.65 | 0.82 | 0.34 | 0.17 | **0.20** | |
| Held/duplicate frames (%) | 0.4 | 0.3 | 0.5 | 9.6 | **2.1** | |

Shot sizes (reference beat logs, classified beats): ~72 % close (MCU/CU/ECU/insert), ~13 % wide. v9 keyframes: ~33 % close,
about half wide or medium-wide.

## What v9 got right (the owner's "camera angles are better")
- Takes 2x longer than v8, camera moving 73 % of the time (v8 63 %), hidden joins: push into a bullet hole (3.5-5 s), into
  light (9 s), door-close wipe (19.5 s), dust wipe (47 s), blast flash (74 s), one real 360 orbit with a post wipe at its
  fastest moment (S3), and a bookend into the eye in the bullet hole.
- Move-to-discover / stop-to-feel, picture-before-word and the portal motif are all in place.

## Why it still doesn't look "animated" like Zelva (ranked by impact)
1. **Shot size: our characters are too small.** Zelva lives in MCU/CU: faces and hands fill the frame (the boy's crying face,
   the driver's open mouth, the old man's eyes). v9 tells most of the story in medium-wides (S1, S2, R1, F1, V1, D1), where
   figures are 1/4 of the frame. H3 animates small figures as a gliding illustration, so the eye reads "moving picture", not
   "cartoon".
2. **Acting: our characters barely perform.** Zelva characters move 2-4x more on their own (0.34-0.82 vs 0.20): mouths
   shout and talk, eyes bulge, hands go to faces, bodies tremble, heads snap. Our prompts asked for stillness ("statue",
   "only his eyes move", "nobody fires", "does not get up"). The rulebook's "statue" means a held composition with a living
   face, not a frozen one.
3. **Camera speed: our moves are gentle.** Median camera speed is 4x lower than Zelva (1.5 vs 6.6) and our fastest moves are 3x
   slower (16.6 vs 50.7). Zelva's whips are violent and its "calm" shots still creep at ~3-7 px/frame. Our prompts say "slow
   creep" in many takes, and the turbo 4-step H3 favours small motion.
4. **Holds too long.** Longest still moment 3.5 s (rulebook max 2.5 s; Zelva 0.5 s): the count close-up, the locked breakfast
   frame, the final push. Zelva never stops completely; even "stillness" has a slow push and a breathing face.
5. **Too many separate clips.** 16 clips of 4-10 s joined by portals still give 24 cuts and 4.4 s average takes. Zelva's
   oners run 19-23 s. Rulebook §8's chaining (each segment starts on the previous last frame) was not used.
6. **Caricature and design.** Zelva: oversized heads (about 1:3), huge hands, bulging eyes, hot-pink skin, thick dark outlines,
   very flat big shapes. Ours: near-realistic proportions (hero 1:5), small heads, fine lines and more background detail, so
   expressions don't read on a phone.
7. **One light for the whole film.** Zelva changes palette with the mood (night blue for grief, furnace orange for panic,
   red sunset for revenge). v9 is warm daylight almost everywhere; only the blast and the courtroom differ. Rulebook §3
   "palette = mood" was not applied.
8. **Lip sync** (owner, 58 s): character lines were placed by take time, not by the mouth in the clip. Fixed: the shout now
   starts when his mouth opens (clip 1.6 s). Rule: place every character line from a mouth check of its clip.

## Rulebook scorecard for v9
| Law | v9 |
|---|---|
| 1 Camera almost always moving, no hold > 2.5 s | PARTLY: 73 % moving; holds up to 3.5 s |
| 2 Move to discover, stop to feel | YES |
| 3 Every move motivated | MOSTLY |
| 4 Hide every join | MOSTLY: portals and wipes, but 24 cuts |
| 5 Picture before word | YES (checked on every key word) |
| §3 Palette = mood | NO |
| §4 Shape language, 0.5 s silhouette anchors | anchors YES, caricature too mild |
| §5 Sound, drop-outs, whooshes | YES |
| §6 Captions | YES (after the review fixes) |

## Proposed changes for the next build (v10)
1. **Shot-size quota:** at least 60 % MCU/CU/ECU/insert; wides only as 1-1.5 s reveals inside a moving take.
2. **Acting line in every clip prompt, per second:** what the face and hands do (mouth opens wide shouting, eyes widen,
   hand trembles, head snaps); one big "explosion" pose per character per scene. Never ask a visible character to stay still.
3. **Camera speed words** ("fast push in 0.6 s", "whip 0.4 s", "constant creep"), and an acceptance gate: run `compare.py`
   on every clip and redo any take with median camera speed < 3 px/frame or a still moment > 2.5 s. A/B turbo v0.1 vs the
   8-step v1.1 / plain H3 on one action take for motion size.
4. **Chain takes into 15-20 s oners** (rulebook §8), joined by portals; target <= 10 cuts.
5. **Push the caricature:** heads 1:3-1:3.5 for every character, hands +25 %, bigger eyes and mouths, thicker outer line,
   flatter backgrounds (keep our palette and woodcut ink so it stays ours).
6. **Palette per act:** cool dawn for the setup, hard noon for the arrest, red dusk for the count and the shot, night indigo
   with fire for the siege, warm amber for the trial.
7. **Character lines placed from a mouth check** of the rendered clip (audio moves, picture never retimed).
