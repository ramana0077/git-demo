# Brunt Films: channel kit (updated 7 Dec 2026)

Brunt Films is its own channel and brand. Everything for it lives in `brunt/`; nothing is shared with any other channel
except the uploader code in `youtube/`. Claude never signs in to the Google account: the owner creates the channel and
approves the uploader once. Uploads are PRIVATE unless the owner says otherwise.

## 1. Identity
| | |
|---|---|
| Name | **Brunt Films** ("brunt" = the hardest part of something: people who take the hit and rise) |
| Handle | **@BruntFilms** (free on 6 Dec; also free: @Brunt.Films, @TheBruntFilms). Re-check right before claiming. |
| Tagline | Stories that hit hard. |
| Content | Short animated films: **true stories** of people against the odds, and **original (fictional) inspiring stories** |
| Country | **India** · language English (Hindi versions possible later) |
| Category | Film & Animation · made for kids: No · altered/synthetic content: Yes |

**True vs fiction (always clear to the viewer):**
- True stories: a "TRUE STORY" tag in the opening, sources in the description, numbers checked in two sources.
- Fiction: no "true story" wording anywhere; the description says "An original story. Characters and events are fictional."
- Never mix: a fictional story is never presented as real, and a real person is never given invented events.

**About / description (YouTube Studio → Customisation → Basic info):**
> Short animated films about people who take the hardest hits life can give, and rise.
> Some are true stories from history, from India and around the world. Some are original stories of our own.
> True stories are marked TRUE STORY, with sources in the description. New films every week.

**Channel keywords:** animated short films, inspiring stories, true stories, animated stories, motivational stories,
history shorts, indian stories, real life heroes, short film, against all odds

## 2. Art (in `brunt/art/`, made by `make_logo.py`, fonts Anton + Oswald, SIL Open Font Licence)
Text only, no characters, no effects, so it fits any story. **Owner's pick (7 Dec): dark banner + amber profile picture**
(ready to upload in `brunt/upload_pack/`, with `0_CHECKLIST.md`). Both schemes:
| | Banner 2560x1440 | Profile picture 800x800 |
|---|---|---|
| Dark | `banner_dark_2560x1440.jpg`: cream BRUNT, amber FILMS, "STORIES THAT HIT HARD" | `avatar_dark_800.jpg`: cream B, amber bar |
| Amber | `banner_amber_2560x1440.jpg` | `avatar_amber_800.jpg` |
All banner text sits inside YouTube's phone-safe band (1546x423). The first (rejected) art is in `art/v1_rejected/`.

## 3. Owner's one-time steps (about 10 minutes)
1. YouTube with your Google account → profile picture → **Settings → Add or manage your channel(s) → Create a channel** →
   name **Brunt Films** (a separate brand channel). Country: **India** (YouTube Studio → Settings → Channel → Basic info).
2. YouTube Studio → **Customisation**: handle **@BruntFilms**; banner + profile picture; paste the description and keywords.
3. **Verify with your phone** (youtube.com/verify): unlocks custom thumbnails and longer uploads.
4. Tell Claude **"sign in Brunt"**: Claude runs `YT_CHANNEL=brunt python3 youtube/yt_publish.py auth-desktop` and gives you a
   Google link; choose the **Brunt Films** channel when Google asks, approve, paste the final page address back. The tool
   prints the signed-in channel and saves `youtube/token_brunt.json` (never committed or printed).
   Note: Google's approval screen shows the uploader app's name, which is currently our older app's name. Optional: create a
   separate "Brunt Films Uploader" app in Google Cloud Console (OAuth client, Desktop type) so the two channels share nothing.

## 4. Posting on command
- One manifest per Short in `brunt/uploads/` (first: `short001_baca_manifest.json`).
- Check (uploads nothing): `python3 youtube/yt_publish.py check brunt/uploads/short001_baca_manifest.json`
- **"Post Short 1"** → `YT_CHANNEL=brunt python3 youtube/yt_publish.py publish brunt/uploads/short001_baca_manifest.json --private`
  (uploads PRIVATE; make it public in the app, or give a time: `--start 2026-12-09T13:30:00Z` = 7 pm IST).
- **Safety:** the manifest names `@BruntFilms`; the tool refuses to upload if the signed-in channel is any other channel.
- After upload, in the YouTube app: Short → Edit → Cover → pick the first frame. Once public: `publish <manifest> --comments`.
- Quota: one Short ≈ 2,150 of 10,000 daily API units.

## 5. Rhythm for an Indian audience
- 3 Shorts a week, same time: **7 pm IST** (13:30 UTC), e.g. Tue / Thu / Sat.
- Mix: true stories (Indian + world) and original inspiring stories, roughly 2 true : 1 fiction to start; measure and adjust.
- Pipeline: idea (research batch or original premise) → owner picks → script + fresh-eyes reviews → sheets/keyframes
  approval → clips → final review → cover (rulebook §9) → manifest → "post".
