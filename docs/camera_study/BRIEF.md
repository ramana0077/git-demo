# Camera-language study: brief for one analyst

You are studying how an animated YouTube Shorts studio ("Zelva", 9:16 true-story cartoons, ~100 s) moves its camera, so we can
write a **camera grammar** for our own original videos (we copy the *craft*, never their characters, frames or stories).
The owner's observations to test, confirm, refine or reject with evidence:
- Emotional moments get camera movement that astonishes and keeps viewers watching.
- Most of the video is continuous camera movement; when the scene changes, the camera zooms into (or through) a character or object to open the new scene.
- There are orbit / "360 drone" moves around characters; the owner wants to know WHEN they are used and HOW the characters (the
  focus character and others) change position in frame during the orbit (static? turning? walking? does the subject stay centred?).

## Your inputs (folder given in your task)
- `strip_NNN.jpg`: 8 s of video starting at second NNN, 6 frames per second, 12 per row, the time stamp in yellow at top-left of each frame. Burned-in captions show the narration.
- `motion.csv`: one row per 0.25 s. `diff` = max frame-to-frame pixel change (a one-row spike >25 with flat neighbours = hard cut;
  a ramp up and down over 0.5 s = whip/swish move), `pan_x/pan_y` = image shift in px at 240 px width (negative pan_x = image moves
  left = camera moving/panning right), `zoom_pct` = image scale change in that 0.25 s (+ = push-in), `roll_deg` = in-plane rotation,
  `parallax` = residual motion not explained by a flat pan/zoom (high, >1.5, with low zoom = 3D move: orbit, dolly past foreground, crane), `words` = narration starting in that bin.
- `transcript.txt`: every spoken word with start-end seconds.

Look at **every** frame of every strip in your range. Use the numbers to check what you see, not instead of looking.

## Output 1: `beats_<from>_<to>.json` in the same folder
A JSON list, one object per **camera beat** (a stretch with one consistent camera behaviour; a new beat starts whenever the move,
its direction or the subject changes, even without a cut). Fields:
- `t0`, `t1` (seconds, 2 decimals); `words` (narration spoken in it)
- `story_function`: hook | setup | escalation | emotional_peak | reveal | action | decision | time_jump | payoff | twist | outro
- `emotion` (what the viewer should feel) and `intensity` 1-5
- `move`: push_in | pull_out | track_lateral | follow | crane_up | crane_down | orbit | whip_orbit | whip_pan | tilt | dolly_through | static | handheld_shake | rack_focus | combination (describe)
- `move_detail`: direction, speed (slow/medium/fast/whip), easing (constant / accelerate / decelerate / ramp), and for orbits the
  **estimated degrees** and direction (clockwise seen from above)
- `start_framing` / `end_framing`: extreme_wide | wide | medium | medium_close | close | extreme_close | insert(object); plus camera height (worm / low / eye / high / bird / top_down) and angle (front / 3-4 / profile / over_shoulder / behind / POV)
- `subject_behaviour`: what the focus character does during the move and **where they sit in the frame at start and end**
  (e.g. "stays centre, turns head toward camera as camera arcs from behind to front"); same for other characters (do they enter, cross, pass the lens as foreground?)
- `foreground`: objects/people passing close to the lens (used to hide joins or add depth)
- `join_in`: how this beat began: continuous (same take) | hard_cut | object_wipe (what object) | through_object (camera flies through window/flame/eye...) | set_change_around_subject | match_cut (what matches) | whip | zoom_into_character_to_new_scene | dissolve | other
- `why_it_works`: one sentence on the viewer effect, tied to the narration at that moment
- `confidence`: high | medium | low

## Output 2: `notes_<from>_<to>.md` in the same folder (max ~60 lines)
Patterns you saw in your range: which emotions get which moves; how scene changes are done; every orbit with its trigger, degrees,
duration and subject behaviour; how long the camera ever stays still and when; speed changes (ease, whip); framing progression
within a take (wide->close?); anything the owner's observations get wrong. Quote time stamps for every claim.

Do not write anywhere else. Do not use paid APIs. Be precise and honest about low confidence.
