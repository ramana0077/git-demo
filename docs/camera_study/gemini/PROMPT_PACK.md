# Gemini reverse-engineering prompt pack (v2)

How to use (Gemini app, 2.5 Pro / Thinking):
1. Start a NEW chat per video. Upload the video once.
2. Send the prompts below **one at a time, in order**, in the same chat. Wait for each answer.
3. Prompt 1 is sent once per 30-second chunk (change the times). Gemini samples about 1 frame per second, so short chunks
   force it to look closer; fast moves (under 1 s) still need care, which is why it is told to scrub.
4. Copy ALL answers into one text file named after the video (e.g. `zelva_titanic.txt`) and upload it to Claude.
   Claude checks them against its own measurements, merges them, and updates the rulebook.

---------------------------------------------------------------- PROMPT 0 (send first, with the video)
You are a senior animation director, cinematographer and film editor. I run an animated YouTube Shorts channel (9:16, 60-100 s true stories, AI-generated: keyframe images then image-to-video). I am studying this video to learn the CRAFT only: camera language, editing, lighting, colour, character design and world design. I will never copy its characters, frames or story.
Watch the whole video with audio. Reply with only:
1. Title/topic, total length, and the narration as a transcript with time stamps every sentence (mm:ss.s).
2. A list of its scenes (time range, place, characters present, time of day).
3. The story structure: hook (first 3 s), setup, turning points, climax, ending/button. Give times.
Then wait for my next prompt.

---------------------------------------------------------------- PROMPT 1 (camera and edit, one 30 s chunk at a time)
(Best: before this prompt, upload a 0.2x-SPEED copy of the same video in this chat, made with plain frame repeat, NOT "smooth"/
"optical flow" slow-mo, and add this line: "Use the 0.2x slow video I just uploaded for this prompt. Its times are 5x real
time: divide every time you read by 5 and always report REAL times. 00:00-00:30 real = 00:00-02:30 in the slow copy.")
Now analyse ONLY 00:00 to 00:30 (I will send the next chunks after). Scrub frame by frame; many moves last under 1 second, so check every half second.
Split it into camera beats: a new beat whenever the camera move, its direction, the subject or the shot changes, even without a cut. Return a JSON list, one object per beat:
t0, t1 (seconds, 2 decimals); words (narration in the beat); story_function (hook|setup|escalation|emotional_peak|reveal|action|decision|time_jump|payoff|twist|outro); emotion + intensity 1-5;
move (push_in|pull_out|snap_zoom|track_lateral|follow|lead|crane_up|crane_down|orbit|whip_orbit|whip_pan|tilt|roll|dutch|dolly_through|rack_focus|static|combination);
move_detail (direction, speed slow/medium/fast/whip, easing: linear/ease-in/ease-out/speed-ramp; orbit degrees and direction seen from above; roll degrees);
start_framing / end_framing (ECU/CU/MCU/MS/MWS/WS/EWS/insert; camera height worm/low/eye/high/bird/top-down; angle front/3-4/profile/OTS/behind/POV; composition: centred/thirds/symmetrical/negative space side);
lens_feel (wide-distorted / normal / long-compressed; shallow or deep focus);
subject_behaviour (what the focus character does, where they sit in frame at start and end; other characters: enter, exit, cross the lens, become foreground);
foreground (what passes close to the lens); join_in (continuous|hard_cut|object_wipe|through_object|set_change_around_subject|match_cut_graphic|match_cut_action|whip|zoom_into_character|dissolve|smash_cut|other);
audio_link (does a sound effect or music hit mark the move? J-cut/L-cut: does sound lead or trail the picture?);
picture_vs_word (does the image arrive before, on, or after the word that names it? by how much);
why_it_works (one sentence, as an editor would explain it); confidence (high|medium|low).

---------------------------------------------------------------- PROMPT 2 (editor's notes, after all chunks)
As a film editor and director of photography, explain this video's camera and editing grammar. Quote time stamps for every claim.
1. Which emotions/story beats get big camera moves and which get stillness? Is there a pattern like "move to discover, stop to feel"?
2. Every scene change: how is it hidden (push into face, through object, wipe, whip, world changes around a still subject, match cut, hard cut)? Which is most common?
3. Every orbit/360: trigger line, degrees, duration, speed curve, what the subject does (static, turning, gesturing), where the subject sits in frame during it, and what is hidden behind foreground at the fastest moment.
4. Shot-size rhythm: how do sizes alternate (wide->close->wide)? Longest hold and why there.
5. Rules of composition: centring vs thirds, headroom, eyelines, the 180-degree line (kept or broken deliberately?), Dutch angles, low/high angle meaning.
6. Speed ramps and easing: how pushes, pulls and whips start and stop.
7. Sound design and music with the edit: hits, risers, silence, J/L cuts, how the narration pace drives cutting.
8. Captions: font, size, position, words per caption, colour, animation, how they avoid faces.
9. The 5 most "professional" techniques in this video that an amateur would miss.

---------------------------------------------------------------- PROMPT 3 (world: scenery, lighting, colour)
Now analyse the WORLD design, scene by scene, with time stamps:
1. Lighting per scene: key light direction, hard or soft, rim/back light, practical lights (lamps, candles, fire, windows, screens), time of day, how lighting changes inside one shot (day/night cycles, flicker).
2. Colour: overall palette per scene (name 4-6 colours with approximate hex), warm/cool contrast between subject and background, colour of shadows (black or tinted?), how colour marks mood shifts (danger, sadness, triumph, flashback, present day).
3. Background design: level of detail vs characters, depth layers (foreground/mid/background), atmospheric haze, how backgrounds are simplified, recurring props, signage/text in the world.
4. Texture and rendering: line weight, outlines, flat vs gradient shading, grain/noise, painterly or vector, depth of field, bloom/glow, motion blur.
5. How locations are kept consistent from different camera angles (landmarks, colours, layout).
6. Write a reusable "world style prompt" (under 120 words) that would make an image model draw new places in this visual language WITHOUT copying any specific location from the video.

---------------------------------------------------------------- PROMPT 4 (characters: how they are constructed)
Now reverse-engineer the CHARACTER design, one entry per recurring character:
1. Shape language: base shapes (circle/square/triangle), proportions (head-to-body ratio, hands, feet), silhouette readability, exaggeration rules (what is enlarged/shrunk and why: hero vs villain vs victim vs comic relief).
2. Face: eye style (size, pupils, whites), nose and mouth design, skin colour treatment, how age, wealth, evil, innocence are signalled.
3. Costume and props: the 1-2 signature items that make them recognisable in a 0.5 s shot; colour coding between characters.
4. Acting: expressions and gestures used at emotional peaks; how big the poses are; blinking, breathing, idle motion.
5. Consistency: does the character stay on model across shots? Where does it drift?
6. Inspiration: which art traditions, artists, animation studios or eras does this style draw from (e.g. mid-century UPA, Cartoon Saloon, Ralph Steadman, Japanese anime close-ups)? Be specific and say how confident you are.
7. Write a reusable "character design recipe" (rules, not copies) for creating NEW original characters in a similar visual language for a different story (e.g. a 1912 sea rescue, a 1960s scientist).

---------------------------------------------------------------- PROMPT 5 (test our hypotheses)
Answer each with CONFIRMED / PARTLY / REJECTED plus time-stamped evidence from THIS video:
H1 The camera is moving at least 75% of the time; no hold lasts longer than about 2.5 s.
H2 Big moves (orbits, whips, rolls, swoops) go on action, danger and surprise; grief, fear, decisions and quiet emotion get stillness or a slow push.
H3 A decision gets a pull-out to a low hero angle, not a push-in.
H4 Orbits are fast (0.3-1.5 s), the subject never walks during them, stays centred, then slides to the edge as foreground; the fastest part is hidden behind something close to the lens.
H5 A true 360 happens at most once per video, at the biggest danger or turning point.
H6 Scene changes: push INTO something (face, object) to leave, pull OUT of a matching shape to enter; or fly through a window/flame/door; or the world changes around a subject who stays still.
H7 Push-ins speed up into a transition; pull-outs slow down out of one; whips land on a hold.
H8 The picture arrives 0.1-0.5 s before the word that names it.
H9 Hard cuts are kept for dialogue, shock and the switch from panic to grief.
H10 The ending mirrors the opening (bookend).
Then list anything this video does that is NOT covered by H1-H10.

---------------------------------------------------------------- PROMPT 6 (our personal touch)
Last question. If I make my OWN channel in a similar genre, what can I change so viewers feel it is clearly a different, original channel while keeping what makes this style addictive?
Give: (a) what must stay (the core retention mechanics), (b) 10 concrete ways to make a distinct signature (palette, character shapes, recurring visual motif, transition signature, title/caption style, opening/ending ritual, narrator persona, sound signature), and (c) what would make it look like a copy and must be avoided.
