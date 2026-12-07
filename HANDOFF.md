# Brunt Films: handoff

## Owner's decisions (6-7 Dec 2026)
- Name **Brunt Films**, handle @BruntFilms, country **India**, English.
- Content: animated **true stories** (people against the odds; India + world) **and original fictional inspiring stories**.
  True and fiction are always labelled clearly (see `channel/CHANNEL_KIT.md` §1).
- Art (owner's pick 7 Dec): **dark banner** `channel/art/banner_dark_2560x1440.jpg` + **amber profile picture** `channel/art/avatar_amber_800.jpg`;
  everything to upload is in `channel/upload_pack/` (start with `0_CHECKLIST.md`). Text only ("BRUNT FILMS" or "B"), no characters, no explosions (`channel/art/make_logo.py`). The first art with
  characters and blasts was rejected (`channel/art/v1_rejected/`).
- Covers per Short still use the poster style (rulebook §9 in `experiments/level1/skill/RULEBOOK.md`), chosen per story.
- Uploads PRIVATE unless the owner says otherwise; post only on the owner's command.

## State
- Channel **created by the owner (7 Dec)**: Brunt Films, @bruntfilms. Uploader signed in 7 Dec (`YT_CHANNEL=brunt` ->
  `youtube/token_brunt.json`, YouTube permissions only, no Drive). Set via API 7 Dec (`youtube/yt_brand.py channel/channel_branding.json`): country IN,
  description, keywords, banner (dark), watermark (amber B). Profile picture: owner uploads it in YouTube (no API).
- **Short #1 PUBLIC since 7 Dec 2026 (owner said "post short1 as public only"): https://youtu.be/oj2nOFdysac** — subtitles,
  cover, playlist "True Stories", comment posted (owner pins it; owner picks the first frame as the Shorts cover in the app).
  The synthetic-content flag did not stick on upload; set afterwards with videos.update (now True). Short #1 (Elfego Baca, "4,000 SHOTS. NOT ONE HIT."): Video `experiments/level1/baca10/final_1440_cover.mp4`
  (not in git), manifest `uploads/short001_baca_manifest.json` (passes `check`), upload kit `experiments/level1/baca10/upload_kit.md`.
- Story ideas: `research/story_candidates_batch1.md` (20 true stories; top 5 Nain Singh Rawat, Job Maseko, Mary Ann Patten,
  Augustine Courtauld, Douglas Mawson). Waiting for the owner's pick.
- Production rules and costs: `experiments/level1/skill/RULEBOOK.md`; next Short ≈ ₹320 and ~3-3.5 h.

## Repo and environment (7 Dec 2026)
- Moved out of the older studio repo into this repo (GitHub `ramana0077/git-demo`, to be renamed to e.g. `brunt-films-studio`;
  public for now, owner's choice). Same folder layout as before, so all script paths still work.
- Cloud environment **"Brunt Films"** (personal) runs `setup/brunt_setup.sh` at start. Its network secrets (ElevenLabs,
  Kie x2, Jarvislabs, Google sign-in Basic for oauth2.googleapis.com) are entered by the owner in the environment's settings.
- YouTube sign-in is per session (not in git): say "sign in Brunt" in a new session.
- Not in git (too big): videos and audio (`*.mp4`, `*.wav`, `*.mp3`). Short #001 is live on YouTube; its audio stems and
  1440 master exist only in the older session's container unless backed up.

## Google Drive backup (7 Dec 2026)
- Folder **"Brunt Films"** in the owner's personal Drive: https://drive.google.com/drive/folders/1Aq1OLJJMoanWnIYW7eggjHVnDp3dLN5Z
  - `Short 001 - Elfego Baca (PUBLISHED)`: finals (1440 with/without cover, 768p, cover version), srt, mix.wav, vo.wav, 4 posters,
    zips of voice lines, music+SFX, the 10 clips used and 7 alternates (15 files, ~900 MB, checksums verified).
  - `Library (every Short)`: sfx_library.zip, music_library.zip, upscaler_weights.zip, channel_art_and_upload_pack.zip.
- Tool: `python3 youtube/drive_backup.py backup/<name>.json [--dry-run]` (re-runs skip files already there).
- Sign-in: separate Drive-only sign-in with the owner's personal account, permission `drive.file` (the app sees only files
  it created): "sign in Brunt Drive" -> `YT_CHANNEL=brunt_drive python3 youtube/yt_publish.py auth-desktop`, saved as
  `youtube/token_brunt_drive.json` (not in git). YouTube stays on the Brunt Films channel sign-in (`token_brunt.json`).
- Every new Short: add `backup/shortNNN_backup.json` (finals, srt, mix, voice lines, clips, covers) and run it after posting.
- `backup/short001_backup.json` and `library_backup.json` point at the old studio container paths (one-time migration);
  restore from Drive into `experiments/level1/baca10/` if Short 001 media is needed again.
