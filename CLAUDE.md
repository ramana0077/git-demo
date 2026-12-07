# Brunt Films studio: instructions for every Claude session

Brunt Films (YouTube @bruntfilms, country India, English) makes short animated films: **true stories** of people who take
the hardest hits life can give and rise (India + world), and **original fictional inspiring stories**.
This repo is ONLY for Brunt Films. Never mix it with any other channel or studio (no shared sign-ins, files or notes).

**First action in every session:** read `HANDOFF.md` (current state, owner's decisions) and
`experiments/level1/skill/RULEBOOK.md` (how every Short is made; the rulebook wins over older notes).

## Owner's standing rules
- **Approvals before spending:** owner approves the script, then the character/location sheets, then the keyframes,
  before any GPU clip rendering. Render ONE take first, run the camera gate, then the rest; stop a batch after two failures.
- **Fresh-eyes reviews at max effort, every Short:** a separate agent (`effort: "max"`) that sees only (1) the spoken lines
  in order, before the owner sees the script, and (2) the `.srt` + frame samples of the final. Questions: what happened and
  why; every event without a spoken cause; dates/order; anything confusing; for the final also on-screen text vs speech,
  text in the bottom 15 %, pop-ups over faces. Fix every gap, re-check the whole script, record findings and fixes in the
  Short's `QA.md`, and tell the owner how many gaps each review found. At most 2 subagents at once.
- **True vs fiction:** true stories get the "TRUE STORY" tag, sources in the description, and key numbers checked in two
  sources (claims marked "by his count"). Fiction says "An original story. Characters and events are fictional." Never
  present fiction as real, never invent events for a real person.
- **Covers:** Zelva poster style, a headline that is literally true, 3 concepts first, cover laid over the first 0.3 s of
  the video (rulebook §9). Channel art stays text-only (BRUNT FILMS / amber B), no characters.
- **Look:** bright high-key daytime (rulebook "brighter daytime" gate), the camera always moving (camera gate).
- **Tools:** images on Kie (Nano Banana, `KIE_API_KEY=proxy-injected`); video clips with open MiniMax H3 on the Jarvislabs
  GPU (`h3open/jl_clips.py`, always pauses); never Kie for video; narration/SFX/music on ElevenLabs; upscale only on the
  GPU (`h3open/upscale_jl.py`, check frame counts). Keys live only in the environment's network secrets.
- **YouTube:** uploads are PRIVATE unless the owner explicitly says public. Commands in `channel/CHANNEL_KIT.md` §4
  (`python3 youtube/yt_publish.py ...`; this repo always uses the Brunt sign-in `youtube/token_brunt.json`). The owner
  approves the sign-in ("sign in Brunt"); Claude never signs in to the Google account itself.
- **Never** print, paste, commit or back up secrets (`token*.json`, `client_secret*.json`, keys).
- **Media backup:** files git can't hold go to the Drive folder "Brunt Films" (`youtube/drive_backup.py`, see HANDOFF).
- **Before the session ends:** commit and push, back up new media to Drive, and update `HANDOFF.md`.

## Map
| Folder | What |
|---|---|
| `experiments/level1/skill/` | rulebook, story pipeline (`story.py`), Kie + ElevenLabs helpers, looks |
| `experiments/level1/h3open/` | open H3 on Jarvislabs (clips), upscale |
| `experiments/level1/baca10/` | Short #001 Elfego Baca: story, QA, mix/finish scripts, covers, upload kit |
| `docs/camera_study/` | camera motion + brightness measurement (`motion.py`, `compare.py`, `lum.py`) |
| `channel/` | channel kit, art, upload pack, branding config |
| `research/` | story candidate batches |
| `uploads/` | one manifest per Short (+ its `_state.json` after upload) |
| `youtube/` | uploader (`yt_publish.py`), channel branding (`yt_brand.py`) |
| `setup/brunt_setup.sh` | run by the environment at session start |
