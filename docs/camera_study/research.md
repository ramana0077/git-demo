# Camera grammar research: moves, invisible transitions, retention, AI prompting

For: Dead Giveaway studio. Vertical 9:16 animated true-story Shorts (60–100 s), made as keyframes first, then open MiniMax H3 in ComfyUI.
Compiled 6 Dec 2026. Every claim has a tag that says how strong the evidence is.

## How to read this

**Evidence tags**
- **[E]** Measured: a peer-reviewed lab study or a large measured dataset.
- **[P]** Platform or model-maker documentation. It is authoritative about the product itself, but self-interested about whether the product works.
- **[C]** Craft consensus: cinematographers, editors and well-known film analyses. Well established in practice, but rarely tested on viewers.
- **[W]** Weak: creator or vendor blogs, single anecdotes, numbers that can't be checked.
- **[S]** My own synthesis or recommendation, with no source behind it. Test it before relying on it.
- **[repo]** The studio's own findings (`experiments/level1/README.md`, `docs/HANDOFF.md`, `h3open/h3wf.py`).

**Limits of this research**
- This session's network allowlist blocked direct page fetches: amara.org, studiobinder.com and premiumbeat.com all failed DNS. Every web source below was therefore read through search-engine extracts, not the full page. Quotes and numbers are given as those extracts reported them.
- §3.4 adds a rough automated measurement of the two reference videos in this pack (`ref/motion.csv`, `ref2/motion.csv`). The analysts' beat files should replace it wherever the two disagree.

---

## 0. The short version

1. **The meaning of each move is stable in craft practice [C].**
   - Push-in: attention, intimacy, "this matters now" (a decision or a realization).
   - Pull-out: context, isolation, irony, release.
   - Arc or orbit: importance, heroism or unity when it is fast and low; tension, menace or obsession when it is slow and the subject is still.
   - Crane: scale, a reveal, an ending.
   - Whip pan: energy, or a jump in time or place.
   - Dolly zoom: shock or unreality. Use it once at most.
2. **The owner's observation 2 is supported by measurement.** In both reference videos the camera almost never stops: about 1% of quarter-second bins are near-still, and the longest still stretch is 0.5 s. Single camera segments contain very large scale changes (×3 to ×50 net), which fits "push through a character or object into the next scene" [S, automated].
3. **How the subject is staged in an orbit (documented craft) [C].**
   - The subject stays centred.
   - The subject does one of three things:
     - stays still (tension);
     - turns against the camera while rising into frame (Michael Bay's "hero" orbit);
     - stays locked in an embrace while the world changes behind (Vertigo).
   - Foreground and background layers give the parallax that sells the move.
4. **For AI, choose the subject's motion with care [S].** If the subject turns against the orbit, the model must invent more of its sides and back. Two options are safer: the subject turns *with* the camera and keeps its face to the lens, or the subject is frozen in a "bullet-time" style shot.
5. **Invisible transitions really go unnoticed [E].** Viewers miss about 25–33% of continuity cuts. They miss more when the cut lands on the start of a motion, and when the audio runs on across the cut. Joining clips with a push-through or an object wipe under continuous narration is the cheapest way to make a chain of 4–15 s AI clips read as one take.
6. **What retention evidence exists [E] [W].**
   - Lab studies show that motion and looming (approaching) objects capture gaze and attention.
   - A physically moving camera engages viewers' sensorimotor system more than a zoom does.
   - Close framing makes viewers attend more to that character's mind.
   - No rigorous study shows that "constant camera motion" or "a pattern interrupt every 3 s" raises Shorts retention. Those are creator folklore [W].
7. **Working safe ranges [S, built on E/C/W].**
   - Visible change every 1–3 s.
   - Outside montages, a hard cut every 4–10 s on average.
   - Montage images at least 0.4–0.6 s each.
   - At most 2–3 "spectacle" moves per Short (an orbit of 90° or more, a dolly zoom, a big crane).
   - Don't stack fast cutting on top of highly arousing content; together they overload viewers.
8. **Prompting rules that hold across models [P/W].**
   - One camera move per clip.
   - Write the camera as: type + amount + speed + target + start and end framing.
   - Describe the subject's motion separately, and say what must stay still.
   - Avoid the word "zoom" unless you want a flat lens zoom.
   - Ask for a foreground element so the move shows parallax.
9. **MiniMax H3 specifics [P + repo].**
   - The first frame is required; the last frame is optional.
   - Keyframes are pinned to exact frames with AddGuide nodes.
   - References are addressed as `<Picture N>`.
   - Hosted H3 Max offers "camera controls": 2–12 camera keyframes, plus a frozen-scene mode where only the camera moves.
   - The studio's workflow (`h3wf.py`) uses `BasicGuider`, so there is **no negative prompt**. Every constraint has to be written positively.
10. **Orbits: the reliable unit is 90° or less per clip [W + repo].**
    - Give the start keyframe only, plus turnaround and location sheets.
    - For 180° or more, chain arcs and hide each seam behind a foreground object passing the lens or a whip added in post.
    - Never pin an end keyframe from behind the character. That is what made the teenager appear twice in Outlaw v2 [repo].
11. **Long takes [W/S].**
    - Chain clips by last frame.
    - Colour-match only the frame at the join.
    - Re-anchor every segment to the original sheets.
    - Keep speed constant across the join: ask the clip before it for "no slowing at the end", and tell the clip after it that the camera is "already moving".
12. The beat-by-beat table is in **§5**.

---

## 1. Film and animation craft: what each move does

### 1.1 Push-in (dolly in)

**What it does to the viewer**
- It draws the viewer emotionally nearer to a face, and often marks a decision or a realization, an "inflection point" ([Panavision](https://www.panavision.com/highlights/highlights-detail/5-ways-one-camera-move-can-be-used-to-different-effect)) [C].
- It points attention at something with emotional or plot weight ([StudioBinder](https://www.studiobinder.com/camera-shots/camera-movements/push-in-shot/)) [C].
- A slow push deepens the viewer's connection in introspective moments and raises tension at a critical moment ([Adorama](https://www.adorama.com/alc/dolly-shot/)) [C].
- One moving shot from wide to close can carry more emotion than a cut between the same two framings ([WeVideo](https://www.wevideo.com/blog/dolly-shots)) [W].

**Why slow pushes work**
- Viewers don't consciously notice them. The opening monologue of *The Godfather* uses a slow, almost invisible pull-back over about 2.5 minutes ([PremiumBeat](https://www.premiumbeat.com/blog/how-camera-movement-conveys-emotion)) [C].
- A Yale cognitive-science thesis notes that modern push-ins usually go unnoticed unless you look for them ([Matyas 2016](https://cogsci.yale.edu/sites/default/files/files/Thesis2016Matyas.pdf)). The search showed only its framing, not its results.

**Timing**
- When the move starts matters more than how long it lasts. A push that starts before the beat announces the effect too early ([Beverly Boy](https://beverlyboy.com/film-technology/push-ins-that-add-story-when-to-move-when-to-hold/)) [W/C].
- M. David Mullen, ASC: moves can be "emotionally motivated", not only motivated by action. When he dollies into a close-up he uses a wider lens (40–50 mm instead of 75–100 mm), so the background perspective changes ([StudentFilmmakers](https://www.studentfilmmakers.com/notes-on-camera-movement-when-to-move-the-camera-and-why-by-m-david-mullen-asc/)) [C].

**Push versus zoom**
- A push changes the perspective of the background; a zoom does not ([No Film School](https://nofilmschool.com/zoom-shots-mean-intimacy)) [C].
- Steadicam clips (a physically moving camera) produced stronger sensorimotor responses (mu-rhythm desynchronization) than zoom or still clips of the same room ([Heimann et al. 2019, PLOS ONE](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6415856/)) [E].
- So prompt for **"dolly / push-in with parallax"**, not "zoom".

**Attention**
- Objects moving toward the viewer (looming) and objects moving across the view capture attention. Receding objects do not ([Franconeri & Simons 2003](https://link.springer.com/article/10.3758/BF03206486)) [E].
- A push-in is therefore an attention device, and a pull-out releases attention.

**Close framing and emotion [E]**
- Close-ups increase viewers' tendency to attend to the mental state of the character shown close, and the effect does not transfer to other characters ([Rooney & Bálint 2018, n=136](https://www.frontiersin.org/articles/10.3389/fpsyg.2017.02349/full)).
- Faces shown closer are judged as more emotionally intense ([Frontiers 2015, n=71](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2015.00944/full)).
- In films, shots with larger faces tend to be shorter ([Attention, Perception & Psychophysics 2015](https://link.springer.com/article/10.3758/s13414-015-1003-5)).
- Practical rule: **push into the character whose inner state the narration is about.**

### 1.2 Pull-out, pull-back reveal and crane-up

- **Reveal.** Start with a tight frame that holds limited information, then widen to show the reality outside it. This is the engine of comic and ironic reveals ([How To Film School](https://howtofilmschool.com/dictionary/pull-back/); [comedy pull-back write-up](https://jokeawhenever-site.pages.dev/blog/the-pull-back-and-reveal-technique)) [C/W].
- **Isolation and scale.** *Gone with the Wind*'s depot shot starts tight on Scarlett and keeps pulling back until she is lost among the wounded, ending on a tattered flag ([Far Out](https://faroutmagazine.co.uk/anatomy-of-a-scene-gone-with-the-wind-aftermath-of-atlanta/), [Filmsite](https://filmsite.org/gonewiththewind.html)) [C].
- **Where to use it.** Receding motion does not grab attention ([Franconeri & Simons](https://link.springer.com/article/10.3758/BF03206486)) [E]. Pull-outs suit endings, breathing room, and irony after a punchline. They work poorly as hooks unless what they reveal is striking in itself [S].

### 1.3 Arc and orbit, including the Bay "hero" 360

**General meaning**
- An arc stresses that the subject is important, and it need not be a full circle. Match the energy of the arc to the emotion of the moment ([StudioBinder, arc shot](https://www.studiobinder.com/camera-shots/camera-movements/arc-shot/)) [C].
- It raises tension especially well when the characters barely move. StudioBinder's examples:
  - the Joker circling Rachel in *The Dark Knight*: "uneasy, almost dizzy";
  - an arc in *Moonlight* that reflects a character's state of mind.
- One AI-tool glossary says a slow arc feels contemplative, a fast arc feels urgent or disorienting, and a full 360° is for climactic or revealing moments ([Morphic glossary](https://morphic.com/ai-glossary/arc-shot)) [W].

**The Bay hero orbit ("Bayhem")**
- The camera slowly circles one or more protagonists at a low angle, usually as they rise up into frame. *Bad Boys* (1995) is the earliest example cited, followed by *The Rock* and *Bad Boys II* ([Business Insider](https://www.businessinsider.in/This-Is-The-Shot-Michael-Bay-Uses-In-All-Of-His-Movies/articleshow/37331377.cms); [Slashfilm supercut](https://www.slashfilm.com/votd-michael-bays-signature-slowmo-lowangle-360degree-shot-supercut/)) [C].
- Telephoto lens plus low angle for scale ([PremiumBeat](https://www.premiumbeat.com/blog/how-to-craft-an-epic-tracking-shot-like-michael-bay)) [C/W].
- From Tony Zhou's *Every Frame a Painting* essay ([Vimeo](https://vimeo.com/99798626)), as summarised by secondary write-ups:
  - Slow motion "sells the moment".
  - Bay layers movement: the camera circles one way while the actor turns the other way, and foreground and background depth layers move "almost like parallax scrolling", which makes even quiet moments feel epic ([Fast Company](https://www.fastcompany.com/3032705/why-do-we-love-michael-bays-cinematic-bayhem)) [C].
  - The subject "counter rotate[s] while standing up from a crouched position" ([PetaPixel](https://petapixel.com/2014/07/15/visually-sophisticated-visually-illiterate/)) [C].
  - Zhou's caution: Bay makes every image dynamic "even when it runs contrary to the theme". The line is quoted in coverage of the essay; I could not tell which page ([MovieMaker](https://www.moviemaker.com/michael-bay-bayhem-video/), [Fast Company](https://www.fastcompany.com/3032705/why-do-we-love-michael-bays-cinematic-bayhem)) [C].

**Other orbit types**
- **Unity.** The Avengers battle shot (about 40 s) moves across all six heroes and is read as camaraderie ([AV Club](https://www.avclub.com/marvel-s-grand-experiment-finally-coalesces-in-a-striki-1833902314); [Inverse](https://www.inverse.com/culture/the-avengers-super-bowl-commercial)) [C].
- **Romance and memory.** In *Vertigo*'s kiss the camera circles the embracing couple while the remembered setting appears behind them ([Méliès glossary](https://melies.co/cinematic-techniques/camera-movement/orbit-360)) [C]. This is the classic set change around a subject.
- **Obsession and breakdown.** In *Blow Out*, De Palma's camera makes six 360° turns around the sound studio after the hero's tapes have been erased. Critics tie the circling move to obsession, after Hitchcock ([The Film Stage](https://thefilmstage.com/features/blow-out-brian-de-palmas-thrillingly-bleak-prescient-view-of-america/); [BFI](https://www.bfi.org.uk/lists/12-masterful-brian-de-palma-set-pieces); [IMDb review](https://s.media-imdb.com/review/rw2088749/)) [C].
- **Frozen moment ("bullet time").** The camera's time is detached from the subject's, so viewers inspect one instant from many angles ([Wikipedia](https://en.wikipedia.org/wiki/Bullet_time)) [C]. The illusion only holds along the planned camera path ([MIT Media Lab](https://www.media.mit.edu/projects/bullet-time-online-gaussian-splat-reconsof-the/overview/)).

**The 180° line**
- Crossing the line during one continuous arc does not disorient viewers. Set up the new axis once the move ends ([MasterClass](https://www.masterclass.com/articles/understanding-the-180-degree-rule-in-cinematography); [Artlist](https://artlist.io/blog/180-degree-rule/); [Frame.io's *Fight Club* example](https://blog.frame.io/2016/08/01/180-degree-rule-and-when-to-break-it/)) [C].

### 1.4 How subjects are staged during an orbit (the owner's questions)

**Does the subject stay centred?**
- Yes. In practice the orbit is defined by a sideways move plus an opposite turn of the camera that keeps the subject centred. If the two drift out of balance, the circle becomes an ellipse or a spiral and the subject wanders in frame ([DroneXL](https://dronexl.co/2025/06/18/how-to-do-drone-orbits-guide); [drone course](https://drone-courses.pages.dev/courses/cinematic-video/orbit-tracking-shots/)) [C/W].
- The direction (clockwise or anticlockwise) decides which side of the subject is revealed first ([Webiano](https://webiano.digital/knowledge-base/drones/aerial-photography-video/orbit-shot/)) [W].

**Does the subject turn against the orbit?** Three documented patterns [C]:
- (a) **Still subject** for tension or menace ([StudioBinder](https://www.studiobinder.com/camera-shots/camera-movements/arc-shot/)).
- (b) **Counter-rotation**, the Bay pattern: the subject turns opposite to the camera, often while rising, to amplify the movement ([Fast Company](https://www.fastcompany.com/3032705/why-do-we-love-michael-bays-cinematic-bayhem); [PetaPixel](https://petapixel.com/2014/07/15/visually-sophisticated-visually-illiterate/)).
- (c) **A couple or group locked together.** Either the world changes behind them (*Vertigo*), or each member gets a moment as the camera passes (*Avengers*).

**Geometry note [S]**
- Counter-rotation adds the subject's own turn to the camera's arc. In the same time the camera sees more of the subject's sides and back. That gives more energy on screen, and more that an AI model must invent.
- Co-rotation means the subject turns *with* the camera and keeps the face toward the lens. The background swings while the face stays readable.
- A frozen subject is the easiest case for a model. Your 180° H3 orbit with an end keyframe from behind showed the teenager twice [repo], which fits this explanation.

**Does a second character stay in the background?**
- Spielberg stages people on several depth planes and has actors move into close-up inside one moving master shot ([No Film School](https://nofilmschool.com/2014/05/study-steven-spielbergs-cinematography-help-you-master-long-take)). Bay layers foreground and background planes [C].
- Practical rule [S]: put the second character on a different depth plane from the focus subject, smaller or softer. Either keep them behind the subject, or let them pass the lens as foreground. A character crossing the lens can also hide a seam between clips.

**Is there parallax foreground?**
- Foreground objects shift more than distant ones during a camera move, and that shift is the cue that sells a 3D move. Dollying through a doorway makes the doorway grow much faster than the room behind it ([Canon](https://cinemaeos.canon.ca/resources/six-ways-to-give-your-filmmaking-depth)) [C].
- For your orbit prompts, always name one near object that will slide past: a fence post, a lamp, a horse's head [S].

**What the reference channel does**
- Your README records that the Zelva reference never shows a full 360°, and uses partial arcs plus fast cuts [repo]. Whether its subjects stay still, counter-rotate or co-rotate should come from the analysts' beat files.

### 1.5 The oner and the long take (Spielberg, Cuarón, Fincher)

**Spielberg**
- His oners are hidden in plain sight because the staging does the work. The rules, as summarised from Tony Zhou's essay ([No Film School](https://nofilmschool.com/2014/05/study-steven-spielbergs-cinematography-help-you-master-long-take); [student summary](https://oss.adm.ntu.edu.sg/fendiyas001/joyride-short-the-spielberg-oner/)) [C]:
  - move the actors;
  - follow their movement;
  - link several "shots" (wide, profile, close-up) into one moving master;
  - keep it short.
- Holding back the cut raises suspense ([*Raiders*, NFS](https://nofilmschool.com/spielberg-oner-raiders)) [C].
- In *Close Encounters*, blocking changes the angle instead of cuts ([NFS](https://nofilmschool.com/close-encounters-oner)) [C].

**Cuarón**
- Long takes "register [events] in real time". In *Gravity* the camera moves from detached observer into the audience's point of view ([Film Comment](https://www.filmcomment.com/interview-alfonso-cuaron/)) [C].
- In *Roma* the camera is a "witness", and he avoids "very subjective" dolly moves ([NFS](https://nofilmschool.com/alfonso-cuaron-interview); [Little White Lies](https://lwlies.com/interviews/alfonso-cuaron-roma)) [C].
- His long takes are read as building immersion and emotional closeness ([NFS](https://nofilmschool.com/2016/08/3-different-ways-alfonso-cuaron-uses-long-takes-his-films); [Reframe](https://reframe.sussex.ac.uk/post-cinema/4-3-isaacs/)) [C].
- The famous *Children of Men* car "oner" is actually six shots joined behind dark car-frame passes ([NFS](https://nofilmschool.com/2017/05/watch-art-artificial-long-take)) [C].

**Fincher**
- "The camera never moves unless it's motivated." Operators match the character's exact speed and direction, starting and stopping with them, so the movement feels invisible ([NFS](https://nofilmschool.com/2017/10/watch-david-fincher-camera-movement-characters); [Kottke](https://kottke.org/17/10/the-movement-of-david-finchers-camera-is-a-surrogate-for-your-eyes)) [C].

**What this means for AI Shorts [S]**
- A "oner" is a choreography of framings, not one long generation. Build it from 4–15 s clips with hidden seams (see §2.3 and §4.5).
- Tie every move to a character's motion or a narration beat, as Fincher does. Otherwise constant motion reads as noise, which is Zhou's criticism of Bay.

### 1.6 Whip pan

**What it does**
- Energy, comic momentum, and a motivated jump in time or place ([CineD](https://www.cined.com/whip-pans-when-and-why-filmmakers-use-them/); [Wikipedia](https://en.wikipedia.org/wiki/Whip_pan); [Edgar Wright analysis](https://generic.wordpress.soton.ac.uk/dpty2/2018/01/03/edgar-wright-is-the-master-of-transitions)) [C].
- In *La La Land*, Chazelle's in-camera whips link two characters without words ([PetaPixel](https://petapixel.com/2017/05/23/watch-la-la-land-camera-man-create-perfect-whip-pans-camera)) [C].
- One transitions guide calls it more distracting than most other transitions and advises using it sparingly (e.g. [Descript](https://descript.com/blog/article/youtube-transitions-that-will-level-up-your-video), [Artlist](https://artlist.io/blog/essential-video-transitions-youtubers-need-to-start-using/)) [W].

**How to build one**
- Both sides go in the same direction at the same speed, and motion blur hides the cut ([NFS](https://nofilmschool.com/how-to-do-a-whip-pan); [CapCut](https://www.capcut.com/features/how-to-make-a-whip-pan-transition-capcut-workflow)) [C].
- Trim clip A where its blur begins and clip B where its blur ends, and match colour and brightness at the join [C].
- Typical length is 6–10 frames at 24 fps: 8 frames in [PremiumBeat](https://www.premiumbeat.com/blog/create-whip-pan-using-built-effects-premiere-pro), 7 in a [Shotcut forum post](https://forum.shotcut.org/t/motion-blur-pan-transition-whip-pan-tutorial-part-one-now-completed/20760/6), 10 in After Effects tutorials [W].

### 1.7 Crane, pedestal and tilt

- Crane up to reveal scale or key information; crane down to land on a reaction ([Dreamina guide](https://dreamina.capcut.com/resource/crane-shot)) [W].
- The crane-up or pull-back is the classic image of isolation and aftermath (*Gone with the Wind*, above) [C].
- In 9:16, moves along the depth axis (pushes) and vertical moves (crane, tilt) use the tall frame better than sideways dollies ([vertical drama guide](https://dev.to/cartney/vertical-video-composition-for-drama-the-2026-guide-567l)) [W]. This fits your measured references, where most motion is scale change (§3.4).

### 1.8 Dolly zoom

- The perspective changes while the subject stays the same size, and viewers read that as wrong. The result is vertigo, unreality, sudden realization or dread. The best-known example is Brody's moment of recognition on the beach in *Jaws* ([Wikipedia](https://en.wikipedia.org/wiki/Dolly_zoom); [Adobe](https://www.adobe.com/creativecloud/video/production/cinematography/camera-shots-and-angles/dolly-zoom-shot.html)) [C].
- It needs depth in the background and medium or medium-long framing. Use it deliberately, not as decoration [C].
- AI note [S]: I found no evidence that current models perform a true dolly zoom reliably on request. Treat it as an experiment, at most once per video.

### 1.9 Animation and anime: graphic and "camera-through" transitions

- **Satoshi Kon** uses three transition types: a general match cut, an exact graphic match, and intercutting between two time periods that mirror each other ([Cartoon Brew](https://cartoonbrew.com/anime/learn-how-satoshi-kon-edited-space-and-time-102014.html); [Filmmaker](https://filmmakermagazine.com/?p=86886)) [C].
  - The *Paprika* opening adds objects that sweep across the frame to wipe a scene, and a zoom out of a TV screen ([UPH paper, in Indonesian](https://ojs.uph.edu/index.php/KOMA-DKV/article/view/4421/pdf); [Honey's Anime](https://honeysanime.com/a-short-piece-paprika-and-the-match-cut)) [C].
- **Shinkai, *Your Name***: door-opening transitions mark before and after; phone-photo transitions skip events. Sideways tracking with parallax sells the montages, and twilight light suggests transitions in time ([Honey's Anime](https://honeysanime.com/stylizing-repetition-kimi-no-na-wa-your-names-visual-language); [Color Culture](https://colorculture.org/your-name-cinematography-analysis/); [Critics at Large](https://www.criticsatlarge.ca/2019/07/anime-logic-your-name-silent-voice.html); [BFI](https://www.bfi.org.uk/sight-and-sound/interviews/trading-places-makoto-shinkai-your-name)) [C/W].
- ***Spider-Verse***: match cuts, wipes made from objects in the scene, and a falling comic book as a transition. The makers considered one continuous camera move through scenes ([editing analysis](https://kevin-waczek.squarespace.com/blog/editing-lessons-from-the-oscar-winning-spider-man-into-the-spider-verse); [Art of the Title](https://artofthetitle.com/title/spider-man-into-the-spider-verse)) [C/W].
- **CG "impossible" cameras**
  - *Hugo*'s opening is a planned, stitched oner that flies through the station and ends on the boy's eye behind the clock numbers ([fxguide](https://www.fxguide.com/fxfeatured/hugo-a-study-of-modern-inventive-visual-effects/); [AWN](https://www.awn.com/vfxworld/vfx-3-d-convergence-hugo); [MUBI](https://mubi.com/notebook/posts/notebook-reviews-martin-scorseses-hugo)) [C].
  - *Panic Room* passes the camera through a keyhole, banisters and a ceiling, using 3D rebuilds of the sets ([SIGGRAPH archive](https://history.siggraph.org/animation-video-pod/panic-room-by-fincher/); [befores & afters](https://beforesandafters.com/2022/03/30/david-had-the-picture-of-the-movie-in-his-head/)) [C].
- **Into the eye for a flashback ("Eye Recall")**: used in *Pierrot le Fou*, *Frozen* and *Doctor Who*. These visions are usually near-instant, a few seconds at most ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/EyeRecall)) [W/C].
  - *Ratatouille*'s Ego flashback (about 10 s) stays on his face going in and zooms back out to return ([Far Out](https://faroutmagazine.co.uk/flashback-scene-ratatouille/); [Gizmodo](https://gizmodo.com/ratatouilles-best-scene-proves-that-sometimes-live-ac-1796491809)) [C].
- **What I could not find**: an authoritative write-up of an anime "camera-through" convention as such. The closest documented forms are graphic matches, zooms through a frame within the frame (a TV screen, a door), eye zooms, and CG fly-throughs.

### 1.10 Speed, easing and duration: rules of thumb

**Sideways speed**
- RED's guideline for 24 fps: move no faster than one full frame width every 7 s, or judder becomes objectionable. The limit is soft, and judder is worse on high-contrast edges ([RED](https://red.com/red-101/camera-panning-speed)) [C].
- Your flat style with thick ink outlines is high-contrast. Fast sideways moves will strobe unless the model adds motion blur [S].
- The reference videos move sideways at a median of roughly 18–26% of frame width per second, about 4–5.5 s per frame width. That is faster than RED's rule [S, automated].

**Easing**
- About 8 frames of ease-in and 8 frames of ease-out on a camera move, and longer eases look smoother ([Toon Boom docs](https://docs.toonboom.com/help/storyboard-pro-20/storyboard/camera/add-ease.html); [instructor course](https://origin-www.lynda.com/Storyboard-Pro-tutorials/Editing-camera-motion/182034/365036-4.html)) [C/W].
- Holds of 4–8 frames before a motion and 6–12 frames after ([motion-graphics guide](https://cursa.app/en/page/timing-and-spacing-making-motion-graphics-feel-intentional)) [W].

**Physically plausible cameras**
- Pixar's layout team uses "physically based" virtual cameras with mathematically true lenses and crane or dolly moves, and adds organic imperfection only when the story calls for it ([IBC](https://ibc.org/interviews/behind-the-scenes-toy-story-4/4109.article); [Pluralsight on *Inside Out*](https://www.pluralsight.com/resources/blog/software-development/camera-structure-language-within-inside); [Pixar paper](https://graphics.pixar.com/library/WinOrLoseCinema/paper.pdf)) [C].

**Orbit speed**
- I found no sourced numbers. Drone guides advise slow, constant speed, very slow for wide orbits, and deliberate speed ramps ([DroneXL](https://dronexl.co/2025/06/18/how-to-do-drone-orbits-guide)) [W]. My working numbers are in §5 [S].

**Montage frames**
- Moving images are remembered better than still versions of the same images ([Matthews et al.](https://www.researchgate.net/publication/5760763_Memory_for_moving_and_static_images)) [E].
- In rapid-sequence tests a moving image needs at least about 400 ms to be retained ([RSVP study](https://www.researchgate.net/publication/299516193_RSVP_at_the_movies_Dynamic_images_are_remembered_better_than_static_images_when_resources_are_limited)) [E].
- Your rule of at least 0.6 s per montage shot is consistent with this [repo].

**9:16 safe zones**
- Keep faces and text out of roughly the bottom 20–25% of the frame and out of the right-hand button column ([AdManage](https://admanage.ai/youtube-shorts-safe-zone); [Syllaby](https://syllaby.io/blog/aspect-ratios-safe-zones-shorts-reels-tiktok/)) [W].
- An orbit pushes the subject sideways in frame, so keep it in the middle vertical band [S].

---

## 2. Invisible transitions

### 2.1 Why they work (evidence)

**Edit blindness [E]**
- About a quarter of cuts between two views of the same scene go unnoticed, and about a third when the cut coincides with the sudden start of a motion ([Smith & Henderson 2008](https://doi.org/10.16910/jemr.2.2.6)).
- Real match-action cuts were missed 32.4% of the time, against 9.4% for cuts between unrelated scenes.
- A follow-up study, read only in summary (Smith & Martin-Portugues Santacreu 2017):
  - removing the motion *after* the cut made cuts easier to spot;
  - audio carried much of the effect: edit blindness "mostly disappear[ed] without audio".
- **What to do:** put seams on a motion, and keep narration or music running across them.

**Time feel [E] (small lab studies; what it means for Shorts is unclear)**
- Scenes joined with continuity cuts are judged *longer* than scenes with discontinuity cuts or no cuts ([Kovarski et al. 2022, Sci. Reports, n=90+60](https://www.nature.com/articles/s41598-022-23992-2); [BPS digest](https://www.bps.org.uk/research-digest/how-film-editing-influences-our-perception-time)).
- Fast-paced clips are overestimated in duration, yet viewers say "time flew" ([Balzarotti et al. 2021, n=70](https://air.unimi.it/retrieve/handle/2434/834643/1776220/2021%20Balzarotti%20Cavaletti%20et%20al%20-%20Postprint.pdf)).
- Stretched-out scenes are overestimated compared with compressed ones ([Liapi et al. 2024](https://doaj.org/article/b10c5279330b428690fd0304f738e9e0)).

### 2.2 Catalogue: which transition fits which beat

| Transition | How it works | Story beats it fits | Building it with AI clips [S unless noted] |
|---|---|---|---|
| **Push-through ("zoom-through")** | The camera pushes into an object or face until a texture fills the frame. The next scene starts on the same texture and opens out. *Hugo* (eye), Eye Recall, *Panic Room* keyhole [C]. | Memory or flashback, a time jump, "inside his head", entering a place. | Make the fill frame the last pinned keyframe of clip A and the first of clip B. Pick a fill that exists in both scenes: flame to campfire, eye to the older self's eye, window to window, coin to sun. |
| **Object or body wipe** | Something in the foreground crosses the lens. Cut while it fills the frame, and start the next shot with a similar obstruction ([Adobe](https://www.adobe.com/creativecloud/video/discover/types-of-film-transitions.html); [Insta360](https://www.insta360.com/blog/tips/how-to-create-film-transitions.html)) [C]. | Change of place at the same time, cross-cutting. | Have a post, a person or a horse pass the lens at the end of A and the start of B. A dark frame also works (the *Children of Men* car). |
| **Match cut** (graphic, action or sound) | The same shape, position or movement on both sides. *2001*'s bone becomes a satellite, covering ages in one cut; *Lawrence*'s match becomes the sunrise ([Wikipedia](https://en.wikipedia.org/wiki/Match_cut); [Open Culture](https://www.openculture.com/2019/09/the-greatest-cut-in-film-history.html); [Bordwell](https://www.davidbordwell.net/blog/2011/05/25/graphic-content-ahead/)) [C]. One source disputes calling the *Lawrence* cut a match cut at all ([NFS](https://nofilmschool.com/lawrence-of-arabia-match-cut-editing-genius)). | A time jump, "this became that", cause and effect, irony. | Generate keyframe B using keyframe A as a composition reference, with the subject at the same screen position and size. |
| **Whip** | Blur in the same direction at the same speed, trimmed at the blur [C]. | Energy, simultaneity, a chase, comic momentum. Use sparingly. | Ask for fast pans at the clip ends, but add the real whip blur in post (6–10 frames), because models tend to morph during very fast motion. |
| **Set change around a still subject** | The subject stays while the world transforms behind them: the *Vertigo* kiss; Gondry's mechanical in-camera changes; *Eternal Sunshine*'s trapdoors ([Méliès](https://melies.co/cinematic-techniques/camera-movement/orbit-360); [Motionographer](https://motionographer.com/2007/05/10/michel-gondry-interview); [Shmoop](https://shmoop.com/study-guides/eternal-sunshine-of-the-spotless-mind/production.html)) [C]. | Time passing (seasons, years), memory, dream, before and after. | Here the model's tendency to morph is useful. One vendor test found "gradually change the background" gave a smooth transition where a 360° move did not ([Artlist](https://artlist.io/blog/ai-video-start-and-end-frame/)) [W]. Pin the subject at the start and end, and change only the location reference. |
| **Through a window, door or screen** | Zoom into or out of a frame within the frame: Kon's TV screen, Shinkai's doors [C]. | Entering a new world or place, before and after. | Push into the window or doorway until its pane fills the frame. Clip B starts inside. |
| **Hard cut on sound or a reaction** | Since the 1970s, about 99% of transitions in popular films are cuts ([Cutting et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803)) [E]. | Shock, a punchline, a twist, the end of a montage. | Use it when a continuous move would soften the punch. |

### 2.3 Hiding seams in chained clips (lessons from fake oners) [C]

**How films did it**
- *Rope*: 10 edits in 80 minutes, alternating hard cuts with cuts hidden on close-ups of a jacket ([Den of Geek](https://www.denofgeek.com/movies/alfred-hitchcock-s-rope-and-the-illusion-of-the-uninterrupted-take/)).
- *Birdman*: about 100 cuts, many hidden with visual effects and whip pans ([CinemaBlend](https://cinemablend.com/new/Birdman-See-All-Places-Where-Camera-Actually-Cut-90537.html)).
- *Children of Men*: during a sideways move, a dark block does not even need to fill the frame to hide a cut ([NFS](https://nofilmschool.com/2017/05/watch-art-artificial-long-take)).
- *1917* also hides its cuts ([NFS](https://nofilmschool.com/1917-camera-edits-oner)).
- *Hugo*'s opening was shot over days on several sets and stitched along a planned path ([fxguide](https://www.fxguide.com/fxfeatured/hugo-a-study-of-modern-inventive-visual-effects/)).

**For AI chains, put each seam [S]:**
- (a) at the peak of a motion blur;
- (b) where a dark or foreground object passes the lens;
- (c) on a fill frame (a push-through);
- (d) never in the middle of a slow move on a face.

---

## 3. Short-form retention: what the evidence says

### 3.1 What YouTube actually measures [P]

- **"Viewed (vs. swiped away)"**: "the percentage of times viewers viewed your Shorts versus swiped away" ([YouTube Help](https://support.google.com/youtube/answer/12220281)).
  - YouTube publishes no official benchmarks for it ([Creator Essentials](https://www.creatoressentials.com/glossary/viewed-vs-swiped-away/)) [W].
- **Views since 31 Mar 2025**: a Shorts view counts every start or replay. The old metric lives on as **engaged views**, which still drive Partner Program eligibility and revenue ([TechCrunch](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted); [YouTube blog](https://blog.youtube/inside-youtube/engaged-views-youtube-explained/)).
- **Replays count**, so average percentage viewed can go above 100%. The retention graph shows whether a loop works ([vidIQ](https://vidiq.com/blog/post/double-youtube-watch-time-looping-shorts); [YouTube Help: key moments](https://support.google.com/youtube/answer/9314415)) [W/P].

### 3.2 Lab evidence on motion, cuts and attention [E]

**Motion and gaze**
- Motion and flicker are the strongest predictors of where viewers look. Moments when everyone looks at the same spot are predicted by motion ([Mital et al. 2011](https://homepages.inf.ed.ac.uk/rhill2/pubs/Mital_(2011)_Clustering_of_gaze_during_dynamic_scene_viewing.pdf)).
- Camera moves steer gaze direction, for example a bias toward the side the camera moves to, and viewers favour the centre of the frame ([Bruckert et al. 2021](https://arxiv.org/pdf/2102.13378)).

**Looming**
- Approaching objects capture attention and receding ones don't ([Franconeri & Simons 2003](https://link.springer.com/article/10.3758/BF03206486)).

**A moving camera**
- A Steadicam move engages viewers' sensorimotor system more than a zoom or a still shot ([Heimann 2019](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6415856/)).
- Camera movement raised viewers' sense of *involvement*, but not necessarily their emotional response ([Yilmaz et al. 2023, n=44](https://www.frontiersin.org/articles/10.3389/fnins.2023.1160843/full)).
- The owner's observation 1 needs care because of this. Movement keeps people engaged, but the *emotion* comes more from close framing on the right face ([Rooney & Bálint 2018](https://www.frontiersin.org/articles/10.3389/fpsyg.2017.02349/full)).

**Pace and overload**
- Fast pacing and arousing content each draw more mental resources. Combined, they overload viewers and recognition and recall drop (Lang et al. 1999, J. Broadcasting & Electronic Media; summarised in [Niederdeppe 2005](https://www.uky.edu/~ngrant/CJT780/readings/Day%2010/Niederdeppe2005.pdf)).
- One secondary summary puts the overload point at 10 or more *unrelated* scene changes per 30 s. I could not check that figure against the original.

**Long-run trend**
- Average shot length in Hollywood films fell from about 15 s to about 3.5 s between 1935 and 2010, while on-screen motion increased ([Cutting et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803)).
- The authors infer that more cuts and more motion both drive attention ([Cutting 2016](https://link.springer.com/10.1186/s41235-016-0029-0)). That is an inference, not a measured audience outcome.

### 3.3 Creator and vendor data (weak; use as context only) [W]

**Benchmarks**
- About 70% viewed (versus swiped) is treated as healthy and 50/50 as average ([ContentMatch](https://contentmatch.io/youtube-shorts-algorithm-viewed-vs-swiped-ratio-2026/); [Humble&Brag](https://humbleandbrag.com/blog/youtube-shorts-benchmarks)).
- Average percentage viewed for Shorts of 60 s or more: 60–75%, with 75% or more strong ([1of10](https://1of10.com/blog/youtube-shorts-analytics/)).
- eMarketer data reportedly puts the overall Shorts average-percentage-viewed benchmark at 84.6% in Q2 2026 ([eMarketer](https://www.emarketer.com/content/emarketer-exclusive-data-shows-wellness-brands-dominate-youtube-shorts-engagement); paywalled, read via summary).

**Length**
- Paddy Galloway's study found longer Shorts (50–60 s) earned more views on average, and that more than 60% of viewers reaching the end predicted success ([thread](https://threadreaderapp.com/thread/1646898356419981315.html); [Blog du Modérateur](https://www.blogdumoderateur.com/youtube-shorts-criteres-favorisent-performances-videos/)). Reports of its sample size disagree.
- Quso found the most median views at 11–20 s, across 108,000 Shorts ([Quso](https://quso.ai/research/youtube-shorts-length)).
- OpusClip claims 15–30 s Shorts reach more than 80% retention, with no method given ([OpusClip](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention)).

**Pacing claims**
- Guides recommend 1.5–3 s per shot ([Shortzly](https://shortzly.com/blog/short-form-video-pacing-editing-guide)).
- One guide claims a 22% retention gain when no unbroken stretch is longer than 3 s ([dev.to](https://dev.to/bulkdl/why-your-video-pacing-is-killing-your-retention-a-shot-by-shot-fix-guide-1ga)). The method is unknown.
- An arXiv study of brand TikToks lists "editing pace" among features linked to engagement, but the size and direction of the effect weren't visible in the extract ([arXiv 2606.16053](https://arxiv.org/pdf/2606.16053)).

**"Pattern interrupt every 3 s"**
- I found no platform or peer-reviewed evidence. The sources contradict each other (every 1.5–5 s) and cite numbers with no source ([CapCut](https://www.capcut.com/create/pattern-interrupt-technique-short-form-video); [OpusClip hooks](https://www.opus.pro/blog/youtube-shorts-hook-formulas)). Treat it as folklore.

**Ads research (different goal: sales, not story retention)**
- Google's ABCDs advise "engaging pacing and tight framing". A Google/Kantar study of 11,000 ads found a 30% lift in short-term sales likelihood for ads that followed the ABCDs ([Google Ads Help](https://support.google.com/google-ads/answer/14783551)) [P].
- TikTok's ad guide recommends quick cuts and varied angles ([TikTok](https://ads.tiktok.com/business/en/guides/video-advertising-guide)) [P].
- A small analysis of four top-ranked TikTok ads found that loudness, duration and pace did not explain performance on their own ([PocketGamer.biz](https://www.pocketgamer.biz/why-louder-ads-dont-always-win-on-tiktok-6154878/)) [W].

**Bottom line**
- No study isolates "continuous camera movement" or "cut rate" as a cause of Shorts retention. The best evidence is lab work on attention.
- The only real test for this niche is the channel's own retention graphs. Compare the dips and holds at each transition type across episodes, using YouTube's key-moments view ([YouTube Help](https://support.google.com/youtube/answer/9314415)).

### 3.4 What the two reference videos in this pack show (automated, rough)

The numbers below come from `ref/motion.csv` (106 s) and `ref2/motion.csv` (97 s): 0.25-s bins measured at 240 px width. My scripts are in the scratchpad (`refstats.py`, `refshots.py`).

| Measure | ref | ref2 |
|---|---|---|
| Near-still bins (zoom under 0.5%, pan under 1 px, parallax under 0.8) | ~1% | ~1% |
| Longest near-still stretch | 0.5 s | 0.5 s |
| Bins with push-in / with pull-out | 59% / 36% | 52% / 42% |
| Bins with strong 3D parallax (above 1.5): orbit, crane, move past foreground | 38% | 46% |
| Median sideways image shift | ~18% of width per s | ~26% of width per s |
| Segments between diff spikes (count; median / mean / longest) | 23; 3.0 / 4.6 / 14.75 s | 27; 2.75 / 3.6 / 10.75 s |
| Large net scale change inside one segment | ×18 (2.75–17 s), ×12 (42.75–47.5 s), ×13 (54.75–57.5 s), ×0.14 (17–25.75 s) | ×54 (63.25–74 s), ×4.4 (3.75–11.75 s), ×0.08 (23.75–30.75 s) |

**Caveats**
- The diff spikes include flash frames, whips and montage frames. The team's own `shots.json` for ref lists only 14 shots (mean about 7.5 s).
- The cumulative scale figures compound measurement noise, so read them as "very large", not as exact values.
- Even so, the pattern is clear and supports the owner's observation 2:
  - the camera is essentially never still;
  - most motion is change in scale (pushes and pulls) plus 3D parallax;
  - single segments contain dives big enough to be push-throughs into the next scene.

### 3.5 Working safe ranges (my synthesis; evidence each rests on in brackets)

- **Something visibly changes every 1–3 s.** That can be a new move phase, a reveal, a subject action or a cut. It need not be a cut [S; Mital E; references S].
- **Average hard-cut interval outside montages: about 4–10 s**, with continuous moves in between. The references suggest about 7 s between real cuts [S]. Below about 3 s with *unrelated* cuts you approach the overload zone, especially in violent or arousing scenes [E: Lang, via a secondary source].
- **Montage beats of at least 0.4–0.6 s per image** [E: RSVP study; repo rule].
- **Ration the spectacle**: 2–3 big moves (an orbit of 90° or more, a dolly zoom, a big crane) per 60–100 s, saved for the hook, the turn and the peak. Zhou's critique of Bay is the risk of a "dynamic image contrary to the theme" [C/S].
- **A 0.3–0.5 s hold before a peak** makes the peak land by contrast. The references never hold longer than 0.5 s [S].
- **Hook**: a looming push-in or a striking reveal inside the first 1–2 s [E: Franconeri; P: ABCD for ads; S].

---

## 4. Prompting AI video models for these moves (2025–2026 sources)

### 4.1 Rules that hold across models

- **One camera move per clip.**
  - Kling's official guide says "one main move per shot" ([Kling](https://kling.ai/blog/kling-ai-camera-control-video-guide)) [P].
  - The MiniMax Director models accept at most three combined commands and recommend two ([Replicate](https://replicate.com/minimax/video-01-director); [fal](https://fal.ai/models/fal-ai/minimax/video-01-director/llms.txt)) [P].
  - Seedance guides say add a second move only after the first one works ([CapCut](https://www.capcut.com/create/seedance-2-0-mini-camera-control-tips)) [W].
- **Camera = type + amount + speed + target.** MiniMax's H3 guide frames a camera move as "the movement itself, its range, and its speed", for example "The camera slowly pushes toward the letter in her hands" ([Luma summary](https://lumalabs.ai/learning-center/articles/minimax-h3-prompting-guide); [ComfyUI H3 prompt guide](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide)) [P/W].
  - Add the start and end framing, in words a reviewer can check: "start front-left, orbit clockwise 25 degrees, move slightly closer, end medium close" ([Atlas Cloud](https://www.atlascloud.ai/ko/blog/tips/kling-4-controlled-camera-movement)) [W].
- **Keep the camera and the subject in separate sentences, and say what stays still.** Runway's Gen-4.5 guide: "Slow push-in toward the saxophonist. He remains completely still throughout…" ([Runware](https://runware.ai/docs/models/runway-gen-4-5/guides/directing-motion)) [P].
  - Troubleshooting blogs name competing motion as the main cause of morphing. Let either the subject or the camera carry the clip, not both, and split ambitious shots into 2–4 s single-action pieces (e.g. [dev.to](https://dev.to/fahhim/why-your-ai-video-prompts-produce-morphing-hands-and-flickering-faces-and-the-syntax-that-fixes-it-2clb), [vdobloom](https://vdobloom.com/blog/ai-video-flickering-morphing-fix/)) [W].
- **Write a camera prompt like a camera sheet**: shot size, angle, movement, speed, emphasis ([Runway](https://runway.com/resources/ai-camera-prompts)) [P].
- **For orbits, name the centre of rotation and the size of the arc** ([Luma](https://lumalabs.ai/news/ai-camera-movement-prompts)) [W]. Say outright that the camera moves while the subject stays put ([Kapwing camera guide](https://www.kapwing.com/resources/the-complete-ai-camera-prompt-guide-77-shots-and-movements/)) [W].
- **Make the end frame a plausible result of the start frame.**
  - Use the same lens feel, subject scale and light ([Higgsfield](https://higgsfield.ai/blog/Kling-3.0-is-on-Higgsfield-User-Guide-AI-Video-Generation); [Dreamina](https://dreamina.capcut.com/ai-video/plan-first-last-frame-transition)) [W].
  - Frames that differ a lot in angle, light or position produce morphing ([Artlist](https://artlist.io/blog/ai-video-start-and-end-frame/)) [W].

### 4.2 MiniMax H3 (open weights in ComfyUI, and hosted)

**Status**
- The open H3-Base weights were released 3 Aug 2026. The open checkpoints run at 768p; the hosted model does 2K, 4–15 s, with audio ([designkit](https://www.designkit.com/blog/minimax-h3-review); [RunPod](https://www.runpod.io/blog/minimax-h3-the-open-weight-omni-modal-video-model-and-what-it-takes-to-run-it); [anikuku](https://anikuku.com/blog/minimax-h3-video-model-guide-2026)) [W].
- The open release does not include H3-Context-IR, the official prompt-preprocessing step. MiniMax publishes prompting guides so users can build their own ([Hugging Face model card](https://huggingface.co/MiniMaxAI/MiniMax-H3); [base guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md)) [P].
- The model card's example writes shots with time stamps: "[Shot 2] At 00:04.500, the camera cuts to a close-up" [P].

**First and last frames** ([ComfyUI docs](https://docs.comfy.org/tutorials/video/minimax/minimax-h3)) [P]
- The first frame is required and the last frame is optional.
- The output aspect ratio follows the input images. An off-ratio first frame is *stretched*; the last frame is centre-cropped.
- Describe the transition between the frames and the audio.

**Multiframe reference** ([ComfyUI multiframe](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-multiframe)) [P]
- Chained "Add Guide" nodes anchor keyframes at set frame indices (needs ComfyUI 0.34.0 or later). `h3wf.py` already does this [repo].
- `<Picture N>` refers to reference slot N. Reference mode can lock a character, style, motion, **camera move** or voice.

**Camera from a reference video (hosted)**
- "Use Video 1 as the camera reference and follow its exact camera path" ([Runware](https://runware.ai/docs/models/minimax-h3/guides/motion-camera-performance)) [P].
- Reference clips must be 2–15 s each, 15 s in total ([fal](https://fal.ai/models/minimax/h3/reference-to-video/llms.txt)) [P].
- Trim the reference clip down to the move ([WaveSpeed](https://wavespeed.ai/blog/minimax-h3/minimax-h3-video-references/)) [W]. Check that the variant you run accepts video input [W].
- **Idea [S]:** if the open `ref2va` checkpoint accepts video references, a 3–6 s grey-box orbit or push could carry the exact path. The grey box could come from Blender, or from a good earlier H3 clip of the same move.

**Camera keyframes (hosted H3 Max)**
- "H3 Max Camera Controls" takes 2–12 camera keyframes of azimuth, elevation and distance. With the prompt blank, the reference scene stays frozen and only the camera moves. Cost is $0.05–0.16 per second ([fal](https://fal.ai/models/minimax/h3-max/camera-controls/llms.txt); [Picsart](https://picsart.com/api-platform/models/minimax-h3-max-camera-controls); [fal guide](https://fal.ai/learn/tools/what-is-h3-max-camera-controls)) [P].
- A community local workflow compiles time-based azimuth, elevation and distance keyframes into a natural-language camera plan for H3. It is deterministic with a fixed seed and does not create a 3D space ([RunComfy](https://www.runcomfy.com/comfyui-workflows/minimax-h3-camera-control-comfyui-orbit-dolly-elevation)) [W].
- Worth opening just to copy the orbit wording it generates [S].

**Known weaknesses**
- Faces, clothes and backgrounds drift over long clips. Don't use the full 15 s without a timeline; contradictory camera instructions lower consistency ([JXP review](https://www.jxp.com/minimax/blog/minimax-h3-review); [Dreamina review](https://dreamina.capcut.com/ai-model/minimax-h3-review)) [W].
- "Orbit clockwise around…" is natural language, not a guaranteed controller ([aireiter](https://aireiter.com/blog/minimax-h3-prompt-guide)) [W].

**Notes specific to this studio's setup [repo/S]**
- `h3wf.py` uses `BasicGuider`, which applies no CFG and has no negative prompt. "Duplicate person" style negatives are impossible here, so write constraints positively: "exactly one boy; he is never shown twice".
- The default is the 4-step turbo add-on with SigmaShift 12/3. Wan's ComfyUI docs warn that 4-step acceleration add-ons can *reduce motion dynamics* ([ComfyUI Wan 2.2 Fun Camera](https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-camera)) [P, for Wan]. If big moves come out timid, A/B the same take on plain H3, which ranked 2nd in the blind test.
- The prompt already ends with "the camera always moves". Keep that, but make the specific move the first camera sentence.
- Licence (HANDOFF): open-H3 output may not be displayed in the US, EU, UK or South Korea. That doesn't change the craft, but it does limit which renders can ship.

### 4.3 Other models: quick notes

- **Hailuo 02 / 2.3 and the "Director" models.** There are 15 bracket commands:
  - `[Truck left/right]`, `[Pan left/right]`, `[Push in]`, `[Pull out]`, `[Pedestal up/down]`, `[Tilt up/down]`, `[Zoom in/out]`, `[Tracking shot]`, `[Shake]`, `[Static shot]`.
  - Use at most three, in the order you want them to happen.
  - "Orbit", "crane" and "dolly zoom" are *not* commands, so describe them in words ([Replicate](https://replicate.com/minimax/video-01-director); [fal](https://fal.ai/models/fal-ai/minimax/video-01-director/llms.txt); [GMI](https://docs.gmicloud.ai/model-quickstarts/video/minimax-hailuo-02)) [P/W]. Whether the brackets work on the 2.3 models is disputed.
- **Kling 3.0.**
  - The official move list includes "orbit slowly". Start and end frames define a transition ([Kling](https://kling.ai/blog/kling-ai-camera-control-video-guide)) [P].
  - 90° orbits are most reliable; full 360° orbits show consistency problems near 270° ([Apatero](https://www.apatero.com/blog/comfyui-kling-3-motion-control-video-workflow-2026), one author) [W].
  - Test for a *false* orbit, where the subject turns like a turntable while the camera stays put ([Atlas Cloud](https://www.atlascloud.ai/ko/blog/tips/kling-4-controlled-camera-movement)) [W].
  - Elements plus a start frame keep characters consistent; Motion Control copies choreography ([Magic Hour](https://magichour.ai/blog/kling-30-reference-guide)) [W].
  - One troubleshooting blog reports that Kling partly ignores negative prompts, so state constraints positively. I could not tell which page said this, so treat it as unverified [W].
- **Veo 3.1.**
  - Google calls the cinematography line "the most powerful" lever, and its guide includes a 180° arc example ([Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)) [P].
  - First and last frames give a controlled move between two viewpoints.
  - **Scene extension** builds clips of a minute or more, each new clip generated from the final second of the last ([Google Developers](https://developers.googleblog.com/introducing-veo-3-1-and-new-creative-capabilities-in-the-gemini-api/)) [P].
  - In-between frames are not always smooth ([DataCamp](https://www.datacamp.com/tutorial/veo-3-1-complete-guide-with-examples)) [W].
- **Wan 2.2.** Natively about 81 frames (about 5 s at 16 fps).
  - **Fun Camera Control** takes a camera path ([ComfyUI](https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-camera)) [P].
  - Orbit add-ons exist: Remade's 360° Orbit for Wan 2.1 I2V (trigger "0rb4it 360 degree orbit"; [Remade Rotate](https://huggingface.co/Remade-AI/Rotate), [360-Orbit](https://cnb.cool/ai-models/Remade-AI/360-Orbit)), and a Wan 2.2 front-to-back orbit add-on ([CivArchive](https://civarchive.com/seaart/models/0adba964e39111d8aef667fe1456b14c/versions/c2ddb14671c862f7219f6321e771f4a4)) [W].
  - Long video: **SVI**. Drift fixes are to raise the sampler shift (8–12), colour-match the boundary frame, overlap 1–3 motion frames, and re-anchor each segment ([wanx-troopers](https://wanx-troopers.github.io/svi.html); [tutorial](https://www.stablediffusiontutorials.com/2026/01/wan22svi-20-pro.html)) [W].
- **Seedance 2.0.**
  - Write "Shot 1, Shot 2…" in order, with time codes for 10–15 s clips ([Runway's Seedance guide](https://runway.com/resources/seedance-2-0-prompt-guide); [Luma](https://lumalabs.ai/learning-center/articles/seedance-2.0-complete-guide)) [W].
  - A reference video can serve as a "one-take continuous shot" camera guide. Seedance *interprets* the clip rather than copying it exactly ([Kapwing](https://www.kapwing.com/resources/how-to-use-seedance-2-0-a-guide-for-ai-video-creators/)) [W].
- **Runway Gen-4.5.** Use the order shot size, angle, movement, speed, emphasis, and keep the subject and camera channels separate (above). The first-frame image is the main anchor ([Runware](https://runware.ai/docs/models/runway-gen-4-5/guides/directing-motion)) [P].
- **Research tools for exact camera paths.** These are mostly for other base models, not H3.
  - ReCamMaster re-renders an *existing* video along a new camera path, with public code ([arXiv](https://arxiv.org/html/2503.11647v2)).
  - CameraCtrl ([arXiv](https://arxiv.org/html/2404.02101v2)).
  - Uni3C, which uses point clouds plus body models ([HF papers](https://huggingface.co/papers/2504.14899)).
  - Blender grey-box renders as a motion or depth reference are a vendor-promoted workflow ([fal blog](https://blog.fal.ai/from-clay-3d-render-to-a-real-action-short-a-3d-to-ai-pipeline-with-total-control/); [invideo FAQ](https://invideo.io/faq/how-do-you-use-a-blender-blocking-render-as-a-camera/)) [W].

### 4.4 Orbits without duplicates: recipes (test these) [S, with the sources noted]

1. **Unit of work: 90° or less per clip**, at 10–30° per second. This rests on the Kling report and your v2 180° failure [W/repo].
2. **Start keyframe only**, plus character turnaround sheets (front, 3/4, side and back views, within the nine-reference limit) and the location sheet [repo]. A pinned 45° keyframe at about 50% of the clip is a possible extra; test it, because extra keyframes caused morphing in v1 [repo].
3. **Subject motion**: still, co-rotating (face kept to the lens) or frozen. Use counter-rotation of more than 60° only when the back view is in the references.
4. **Write it fully**: centre of rotation; direction (clockwise seen from above); degrees; height; speed; start and end framing; what stays still; "exactly one ___"; one foreground object that slides past.
5. **Example wording** (base-guide style; adapt it to `h3wf.py`'s fields):
   > Low-angle medium shot of the boy (<Picture 2>) in the farmyard (<Picture 3>). The camera arcs slowly about 90 degrees clockwise around him at a constant distance, keeping him in the centre of the frame. He stands still and slowly lifts his head toward the camera as it moves. The barn and fence slide past behind him; a fence post passes close to the lens. Exactly one boy is in the scene and nobody else enters. The move ends on his three-quarter profile in medium close-up.
6. **Check for a false orbit.** The subject must not spin like a turntable while the background stays fixed. The background must slide and show parallax [W].
7. **180° or more**: chain two 90° clips and hide the seam with a foreground pass, a dark frame or a whip added in post. Or cheat as *Rope* and *Children of Men* did: cut away to an insert or reaction mid-orbit and resume [C/S].
8. **Frozen-moment orbit for a peak instant** (the shot, the fall). Hosted H3 Max with a blank prompt freezes the scene natively [P]. In open H3, say "time is frozen: the boy, the smoke and the dust hang motionless; only the camera moves". This is cinematic, matching the *Matrix* bullet-time grammar, and it is easier for the model because nothing on the subject moves [S].

### 4.5 Long takes by chaining clips [W/S]

- **Chain** the last frame of A to the first frame of B. This is the standard Flow/Veo practice; Veo's own extension uses the final *second* ([Google Developers](https://developers.googleblog.com/introducing-veo-3-1-and-new-creative-capabilities-in-the-gemini-api/); [DataCamp](https://www.datacamp.com/tutorial/veo-3-1-complete-guide-with-examples)) [P/W].
- **Drift builds up**: camera speed, atmosphere, geography and faces. Re-anchor every segment to the same original sheets, not just to the previous clip ([invideo](https://invideo.io/faq/reference-to-video-vs-startend-frame-chaining-which/)) [W].
- **Colour**: match only the boundary frame to a reference, not every frame ([wanx-troopers](https://wanx-troopers.github.io/svi.html)) [W].
- **Carry the velocity across the join.** Chaining on a single frame loses the camera's velocity.
  - Ask A for "constant speed, no slowing at the end".
  - Tell B "the camera is already moving forward at the same speed from the first frame".
  - Optionally pin 2–3 frames from A's tail as AddGuide frames at the start of B, like SVI's overlapping motion frames. Test this; it is my hypothesis [S].
- **Seams**: at blur peaks, foreground passes or fill frames, with continuous narration or music over them [E: edit blindness, audio effect].

### 4.6 Push-through scene change: a recipe [S]

1. Choose a **bridge texture** that exists in both scenes: an eye, a flame, a dark hat crown, a window pane, a coin or sun, a pool of water.
2. **Clip A**: a steady push-in to an extreme close-up, until the texture fills the frame. Pin that fill frame as A's last keyframe. Prompt "constant speed, no slowing at the end".
3. **Clip B**: pin the *same* fill frame, or a colour-matched variant, as the first keyframe. The camera keeps moving forward, or pulls back, to reveal the new scene. Pin the new scene's keyframe near the end of B.
4. **Edit**: cut on the fill frame. Optionally use a 2–4 frame dissolve or a little motion blur. Keep the narration running and add a soft whoosh or sound bridge under the join [E: audio and edit blindness].
5. **Variants**: push into a window or doorway to reach a new place; push into a face for a memory (keep a flashback short, seconds); the match-cut version, where only the composition carries across.

### 4.7 Failure modes and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| The picture morphs or cross-fades instead of the camera moving | Start and end keyframes differ too much in angle, light or position ([Artlist](https://artlist.io/blog/ai-video-start-and-end-frame/)) [W]; too many keyframes per shot [repo] | Fewer keyframes. Make the end frame a plausible result of the start: same lens, scale and light. Describe the path in words. Use start-only keyframes for big arcs. |
| A character appears twice during an orbit | The model satisfies a front reference *and* an end keyframe from behind at once [repo]; arc too large [W] | 90° or less; start-only; turnaround references; co-rotating or frozen subject; write "exactly one ___". |
| The subject spins like a turntable but the camera doesn't move | Orbit wording is ambiguous [W] | "The camera travels around him; the barn behind him slides past; he stays facing ___". |
| The move is too timid or the camera barely moves | Few-step distilled models reduce motion (Wan docs) [P]; vague verbs | State the amount ("from medium shot to extreme close-up", "90 degrees"). A/B against plain H3. |
| Identity or clothes drift over a long clip | Long durations without a timeline [W] | Shorter clips; references in every clip; shot-by-shot timeline. |
| Colour or contrast drifts along a chain | Re-encoding, or sampler shift [W] | Colour-match the boundary frame; re-anchor references. |
| The move looks like a flat lens zoom | The prompt said "zoom" | "The camera moves forward; a foreground post passes; background perspective changes". |
| Judder or strobing on sideways moves | 24 fps plus high-contrast line art ([RED](https://red.com/red-101/camera-panning-speed)) [C] | Slower sideways speed (at least 5–7 s per frame width), motion blur, or a push or crane instead. |
| The subject keeps acting when you wanted a camera-only move | The model invents action | "He remains completely still; only the camera moves" ([Runware/Runway](https://runware.ai/docs/models/runway-gen-4-5/guides/directing-motion)) [P]. |
| Negative constraints are ignored | Your workflow has no negative prompt (`BasicGuider`) [repo] | Write every constraint as a positive statement. |

### 4.8 Tests worth running before you write the grammar into the skill [S]

1. **90° orbit.** Compare start-only, start plus a pinned 45° keyframe, co-rotation and counter-rotation, three seeds each. Score duplicates, face stability and background parallax.
2. **Push-through seam.** Compare a shared fill frame with no shared frame. Show both to a fresh viewer and ask whether they saw a cut.
3. **Turbo 4-step versus plain H3** on the three biggest moves of the next Short.
4. **On the channel.** Log the transition type at every seam. Over 3–5 episodes, compare the retention-graph slope in the 2 s after each type: push-through, object wipe, hard cut, whip.

---

## 5. Camera grammar table (synthesis: craft [C] plus evidence [E] plus reference measurements; the numbers are starting points [S])

**Speed scale** (calibrated loosely on the references and on RED's rule)
- **Creep**: scale +2–5% per s (medium shot to medium close-up in about 7 s); sideways under 10% of frame width per s; orbit 5–10° per s.
- **Slow**: scale 5–12% per s; sideways 10–20% per s; orbit 10–20° per s.
- **Medium**: scale 12–30% per s (the references' median push is about 25% per s; medium shot to close-up in about 3 s); orbit 20–35° per s.
- **Fast**: scale above 30% per s; snap pushes of about 1 s.
- **Whip**: about one frame width in 0.25 s or less, with blur, 6–10 frames.
- **Easing**: about 8 frames each end, except across seams, where speed must stay constant.

| Story beat → emotion | Move | Speed and easing | Duration | Framing start → end | Subject staging | Transition out |
|---|---|---|---|---|---|---|
| **Hook** (first 1–2 s) → shock, curiosity | Looming push-in on the most striking image, or a snap pull-back reveal when the context *is* the hook | Fast; ease-out landing on the key word | 1.5–3 s | Medium close-up → close-up (push) / extreme close-up → wide (reveal) | Already mid-action; face toward the lens | Continuous into the next beat, or a hard cut on the first key noun |
| **Setup** (place and time) → orientation | Descending crane or pedestal into a push, or a sideways track past foreground | Slow to medium, constant; ease-in | 3–6 s | Extreme wide, high → medium shot, eye level | Character small, then growing; foreground passes | Continuous, follow |
| **Character intro / bond** → warmth | Slow push, or a 30–45° arc to the 3/4 front | Slow; ease in and out | 3–5 s | Medium shot → medium close-up | Doing something characteristic; looks up as the camera arrives | Match cut or object wipe |
| **Exposition / journey** → momentum | Sideways track or follow with foreground parallax | Medium, constant (about 4–7 s per frame width; watch judder) | 4–10 s | Wide → medium shot | Moves in the direction of travel; the camera matches their speed (Fincher) | Whip added in post, or a foreground wipe |
| **Rising tension / dread** → unease | Creeping push, or a slow 15–45° arc on a long lens | Creep, no visible ease | 4–8 s | Medium shot → close-up | Still; threat or second character soft in the background | Hard cut on a sound (shot, door), or push-through |
| **Menace arrives** → fear | Low-angle push on the antagonist, or a slow arc around the victim | Slow to medium | 2–4 s | Wide or medium shot, low → medium close-up, low | Victim still and centred; antagonist enters as foreground | Smash cut |
| **Realization / shock** → jolt | Snap push to extreme close-up (or a dolly zoom, at most once per video) | Fast, ease-out | 1–2 s | Medium close-up → extreme close-up | Frozen face; eyes move | Smash cut, or push-through into a flashback |
| **Memory / backstory** → longing | Push-through into the eye or an object, **or** an orbit while the background changes (*Vertigo*) | Medium, decelerating into the fill frame | 2–4 s, plus the flashback beat | Close-up → fill → (new scene) fill → medium shot | Subject unchanged while the world changes | Reverse push-through back to the present |
| **Time jump** → passage of time | Match cut (same composition), a set change around a still subject, or crane up to the sky then down into the new time | Slow to medium | 1–3 s | Identical framing on both sides | Same pose and position, the world aged | Match cut |
| **Decision / vow / turning point** → resolve | Slow push landing on the decisive word, or a low "hero" arc of 60–120°, subject rising (Bay) | Slow, feels like slow motion | 3–6 s | Medium shot, low → medium close-up, low | AI-safe: co-rotate with the face to the lens; counter-rotate only with back-view references | Push-through, or a hard cut on the vow |
| **Action burst** → excitement | Tracking or follow shots, whips, short shakes; montage | Fast | 0.5–2 s per beat; montage frames at least 0.4–0.6 s | Mixed | Cut on the action; continuous audio | Whip, or a cut on action |
| **Emotional peak** (grief, love, loss) → empathy | Slow 45–90° orbit around a still subject or an embracing pair, **or** a frozen-moment orbit (90–180°, 2–4 s) for a violent instant | Slow, constant; ease-in only | 4–8 s | Close-up → medium close-up at the same distance (orbit) | Centred; still or co-rotating; foreground slides past | Slow pull-out, crane up, or dissolve |
| **Isolation / aftermath** → loneliness, consequence | Long pull-back or crane-up (*Gone with the Wind*) | Slow, decelerating | 4–8 s | Close-up → extreme wide, high | Small, alone, still | Fade or hold, or crane down into the next place |
| **Reveal / twist / irony** → surprise | Pull-back reveal, or a pan or whip to the new information | Medium to fast, ease-out | 2–4 s | Close-up → wide | The reveal itself must be striking (receding motion doesn't grab attention) | Hard cut for the punch |
| **Payoff / justice** → closure | Steady push to the face, or a rising crane | Slow | 3–5 s | Medium shot → close-up, or medium shot → wide high | Calm, facing the lens | Continuous into the outro |
| **Outro / loop** → reflection; replays | Slow pull-out or crane-up whose final frame matches the first frame | Slow | 2–4 s | Close-up → wide | Composed to match frame 1 | Loop seam (replays count toward views) |

**How the owner's observations hold up**
- (1) "Emotional moments get astonishing moves": supported by craft. The lab data adds a nuance: movement raises *involvement*, while close framing on the right face carries the *emotion* [E].
- (2) "Mostly continuous movement, scene changes by zooming into a character or object": supported by the reference measurement (§3.4) and by well-documented push-through devices (*Hugo*, Eye Recall, *Panic Room*) [C].
- (3) Orbits: the craft says *when* they are used (heroism or decision, unity, romance or memory, menace, the frozen instant). The analysts' beat files should say *how* this particular channel stages them.
