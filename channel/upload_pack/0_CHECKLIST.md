# Brunt Films: upload checklist

**Short version (~5 min for you):** do A1, B3 (handle), B6 (profile picture), C9 (verify) and D10 (approve the sign-in).
Claude then sets the rest through the YouTube API (`youtube/yt_brand.py brunt/channel_branding.json`): country, keywords,
description, banner and watermark, and posts the Shorts. The steps below are the full manual route if you prefer to do it all yourself.

Handle @BruntFilms re-checked free on 7 Dec 2026. Files in this folder are numbered in the order you need them.

## A. Create the channel
1. YouTube (logged in to your Google account) -> profile picture -> Settings -> **Add or manage your channel(s)** ->
   **Create a channel** -> name: `Brunt Films`  (this creates a separate brand channel; your other channels are untouched).
2. YouTube Studio -> Settings -> Channel -> Basic info -> **Country of residence: India**.
   Keywords (same page), paste:
   `animated short films, inspiring stories, true stories, animated stories, motivational stories, history shorts, indian stories, real life heroes, short film, against all odds`

## B. Customisation (YouTube Studio -> Customisation)
3. **Handle:** `@BruntFilms`
4. **Name:** `Brunt Films`
5. **Description**, paste:

   Short animated films about people who take the hardest hits life can give, and rise.
   Some are true stories from history, from India and around the world. Some are original stories of our own.
   True stories are marked TRUE STORY, with sources in the description. New films every week.

6. **Picture:** `2_profile_picture_800x800.jpg` (amber "B")
7. **Banner image:** `1_banner_2560x1440.jpg` (dark, BRUNT FILMS). YouTube's crop preview should show all the text on every device.
8. **Video watermark** (optional, bottom-right of every video): `3_video_watermark_150x150.png`, display: entire video.

## C. Verify
9. **youtube.com/verify** with your phone number (unlocks custom thumbnails and longer videos).

## D. Connect the uploader (once)
10. Tell Claude **"sign in Brunt"**. Open the Google link Claude gives you, choose the **Brunt Films** channel, approve,
    and paste the final page address back. Claude confirms the channel name.

## E. Post
11. Tell Claude **"post Short 1"**: it uploads PRIVATE with all the text in `4_short001_text.txt`.
    Or say "post Short 1 public at 7 pm IST on <date>" to schedule it.
12. In the YouTube app: the Short -> Edit -> **Cover -> first frame** (the poster, also in `5_short001_cover.jpg`).
13. After it is public, tell Claude "post the comment", then pin it (Studio -> Comments -> ⋮ -> Pin).
