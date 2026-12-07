"""Elfego Baca v10: v9's story and narration, rebuilt with the v9 lessons (docs/camera_study/v9_vs_zelva.md):
- owner-approved bold caricature sheets (big heads, expression rows; look_dg2), approval gates before any GPU work;
- 10 long takes (9-15 s, one H3 clip each, <= 10 cuts), most keyframes MCU/CU/ECU/insert (~74 %);
- a per-second ACTING line in every take (faces and hands always alive) and FAST camera wording;
- a palette per act: cool dawn (hook) -> hard noon (Frisco, arrest) -> red dusk (count, shot) -> apricot sunrise (revenge)
  -> red afternoon into dusk (siege) -> night indigo with orange firelight (orbit) -> dawn to afternoon (breakfast,
  surrender) -> warm amber (trial);
- picture-led: clips play whole at natural speed, narration placed into the picture ('vo'), character lines placed from a
  mouth check of the rendered clip.
Pin: [t, look blocks, keyframe description, shot number, location]."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
LOOK = json.load(open(os.path.join(H, '..', 'skill', 'look_dg2.json')))
CH = json.load(open(os.path.join(H, 'characters.json')))
C, E, L, G = 'CHAR', 'ENV', 'LENS', 'DG'
def b(*x): return ' '.join(x)
EL = 'the boyish teen deputy <elfego> (big round young face, wide flat-brimmed black hat, turquoise neckerchief, charcoal vest with a crude tin star)'
PR = 'the round drunk cowboy <prisoner> (battered cream hat, rust-red shirt, big red bulb nose, gap-toothed)'
BO = 'the triangle-shaped cowboy boss <boss> (tall pinched tan hat, pointed blond moustache, long sandy duster)'
FO = 'the square heavy foreman <foreman> (dark grey hat, walrus moustache, sandy-brown vest)'
DE = 'the tall county deputy <deputy> (black bowler hat, round spectacles, short black beard, bottle-green coat, brass star)'
DOOR = 'one rough single plank door of grey weathered boards'
DAWN = 'Light: cool blue-grey dawn with the first thin ochre rays.'
NOON = 'Light: hard bright midday sun from high left, short teal shadows.'
DUSK = 'Light: red-orange dusk, a low sun from the left, long indigo shadows, a deep red sky.'
SUNRISE = 'Light: apricot sunrise behind, long cool shadows.'
NIGHT = 'Light: night, deep indigo darkness lit only by flickering orange firelight through holes and gaps.'
AMBER = 'Light: warm amber window light, dusty air.'
T = []; now = [0.0]
def take(name, dur, chars, pins, move, vo):
    t0 = now[0]; now[0] += dur
    T.append(dict(name=name, t0=round(t0, 2), t1=round(t0 + dur, 2), dur=dur, chars=chars, loc=None, move=move,
                  pins=[[round(t0 + p[0], 2)] + p[1:] for p in pins], vo=[[f, round(t0 + r, 2)] for f, r in vo]))
# 1 HOOK: the door -> through a bullet hole -> the calm face behind it (cool dawn)
take('H1', 12, ['elfego'], [
 [0.05, b(E, L), 'Extreme close-up of ' + DOOR + ' set in a mud-plastered pole wall: one splintered round bullet hole fills the frame centre, raw pale wood, the hole pitch dark. ' + DAWN, 1, 'jacal'],
 [1.6, b(E, G), 'Medium shot, frontal: ' + DOOR + ' in the mud wall of a tiny pole hut, riddled with hundreds of small dark round bullet holes, gunsmoke drifting. ' + DAWN, 1, 'jacal'],
 [3.6, b(E, L), 'Inside a dark tiny hut, extreme close-up: one small round bullet hole in a plank door glowing ochre, a thin straight beam of light toward the lens, indigo darkness around it.', 1, 'inside'],
 [5.0, b(C, L, G), 'Close-up, camera above looking down: the face of ' + EL + ' as he lies flat on his back on a dirt floor, hat brim pushed up, calm heavy-lidded eyes looking straight into the lens, a small cocky half-smile; thin ochre beams of light cross just above his face. Not a scratch on him.', 1, 'inside']],
 '00:00-00:01.5 the camera pulls straight back fast from the hole (ease-out) to reveal the riddled door; 00:02-00:03.5 it rushes forward and flies straight INTO one bullet hole; the frame goes dark and opens inside the hut on the glowing hole; '
 '00:03.6-00:05 the camera spins round and drops onto <Subject 1>\'s face. Acting: 00:05 his eyes flick open and look into the lens, 00:06 one eyebrow rises, 00:07 a slow cocky half-smile, 00:08 he blows a speck of dust off his lip. '
 '00:09-00:12 constant slow push into his eye, then the camera tilts up into one bright beam until warm light fills the frame. He stays lying down.',
 [('N01_t1', 0.4)])
# 2 SETUP: Frisco, 1884 (hard noon)
take('V1', 10, ['prisoner'], [
 [0.05, b(E, G), 'A huge white-hot sun disc in a pale sky over a mountain valley in New Mexico, 1880s; far below a tiny farming village of flat-roofed adobe houses. ' + NOON, 1, 'frisco'],
 [2.5, b(C, L, G), 'Low-angle close-up in the dusty village plaza: ' + PR + ' on a galloping brown horse, mouth wide open in a drunken whooping laugh, firing his revolver into the air, other riders and dust behind. ' + NOON, 1, 'frisco'],
 [4.8, b(C, E, L), 'Close-up: a Hispanic village woman in a bone-white shawl ducks behind an adobe wall clutching a little boy, both with huge frightened eyes, a bullet chipping the wall above them. ' + NOON, 1, 'frisco'],
 [6.8, b(C, E, L), 'Close-up: an old Hispanic village lawman with a grey moustache and a dented badge peeks out from behind a half-open BLUE wooden door, sweating, eyes wide with fear. ' + NOON, 1, 'frisco']],
 '00:00-00:02 the camera drops fast out of the sun down into the village; 00:02.5 it whips sideways alongside <Subject 1> (whip 0.4 s): he whoops, mouth huge, fires into the air twice, his belly bouncing; '
 '00:04.5 whip to the woman and boy, who flinch and squeeze their eyes shut as dust bursts above them; 00:06.5 whip to the old lawman, then a fast constant push straight at his face that never stops: he swallows, his moustache trembles, he yanks the blue door shut and the camera rushes on into the blue planks until they fill the frame. He never comes out.',
 [('N02_t1', 0.3)])
# 3 THE ARREST, THE RIDE-IN (noon -> late afternoon)
take('A1', 13, ['elfego', 'prisoner', 'foreman'], [
 [0.05, b(C, E, G), 'Very low angle medium close-up: ' + EL + ' strides straight at the lens down the sunny plaza, jaw set, a shut blue door passing in the foreground; his vest has NO star yet. ' + NOON, 1, 'frisco'],
 [2.6, b(C, L), 'Close insert, camera moving backward ahead of him: the big bony brown hands of ' + EL + ' pin a crude lopsided tin star, hand-cut from a tin can, onto his charcoal vest; turquoise neckerchief at the top of the frame. ' + NOON, 1, 'frisco'],
 [4.7, b(C, G), 'Medium close-up, three-quarter: ' + EL + ' grabs ' + PR + ' by the collar and twists the revolver out of his fist; the fat cowboy\'s eyes bulge, mouth a round O, his hat flying off. ' + NOON, 1, 'frisco'],
 [7.3, b(C, E, G), 'Late afternoon, camera at ground level: a gang of angry cowboys gallops straight at the lens in golden dust, ' + FO + ' on a big white horse in front, yelling with his mouth wide open.', 1, 'frisco'],
 [10.4, b(C, E, G), 'Late afternoon, over the shoulder of ' + EL + ' (his flat black hat brim and turquoise neckerchief big and soft in the near foreground): the line of cowboys has stopped fifteen metres away, ' + FO + ' in the middle on the white horse, glaring.', 1, 'frisco']],
 '00:00-00:02.5 from the very first frame the camera races backward fast and low ahead of <Subject 1>; 00:02.5 it tilts down to his hands: he pins the tin star on without breaking stride and taps it once; 00:04.5 a fast 90-degree arc as he snatches the gun from <Subject 2>, who squeals and wobbles; '
 '00:07 the camera drops to the ground and races backward in front of the galloping riders (fast); 00:09.5 the horses skid to a stop, the camera rises and whips 120 degrees round behind <Subject 1>\'s shoulder (0.5 s), then pushes forward fast past his shoulder toward the foreman, still moving at the last frame. Acting: the foreman snarls and spits; <Subject 1> rolls his shoulders once. Nobody fires.',
 [('N03_t1', 0.2), ('N04_t2', 7.5)])
# 4 THE COUNT (red dusk; stillness = a living face + constant creep)
take('C1', 9, ['elfego', 'foreman'], [
 [0.05, b(C, L), 'Extreme close-up, frontal: the eyes of ' + EL + ' narrowed in a cold stare, a bead of sweat at his temple, the flat black hat brim across the top of the frame. ' + DUSK, 1, 'frisco'],
 [3.3, b(C, L), 'Close-up, low angle: ' + FO + ' on his white horse sneers, one eye twitching, his thick fingers hovering over the revolver on his hip. ' + DUSK, 2, 'frisco'],
 [6.0, b(C, L), 'Extreme close-up: the bony right hand of ' + EL + ' spread over the wooden grip of his holstered revolver, fingers flexing, the turquoise neckerchief end at the frame edge, red dust in the air. ' + DUSK, 3, 'frisco']],
 '[Shot 1] a fast constant push straight into <Subject 1>\'s eyes, his face clearly bigger every second; acting: his lips move once, his nostrils flare, a sweat drop runs down. [Shot 2] At 00:03.25 a hard cut to <Picture 2>: a fast push-in with a slight arc; acting: the foreman\'s grin twitches, he spits sideways, his fingers drum on his holster. '
 '[Shot 3] At 00:05.95 a hard cut to <Picture 3>: a fast push-in that never stops; acting: the fingers flex, curl, and tighten on the grip. He has not drawn yet.',
 [('ELFEGO', 0.5)])
# 5 THE SHOT AND THE HORSE (red dusk)
take('R1', 9, ['elfego', 'foreman'], [
 [0.05, b(C, G), 'Close over the right shoulder of ' + EL + ' (hat brim and turquoise neckerchief soft in the near foreground): his own arm thrust forward, revolver firing, a big flat orange muzzle flash; the riders fifteen metres away. ' + DUSK, 1, 'frisco'],
 [1.4, b(C, L, G), 'Close-up: ' + FO + '\'s face, eyes bulging in shock, mouth wide, as his big white horse rears up beneath him, the horse\'s head and flying mane filling the side of the frame. ' + DUSK, 1, 'frisco'],
 [3.3, b(E, G), 'Medium shot, low angle: the big white horse topples over backward onto the foreman in an exploding cloud of red dust, other horses scattering. No blood. ' + DUSK, 1, 'frisco']],
 '00:00-00:01 the shot: the camera jolts with the recoil; 00:01-00:02 a fast whip-orbit (0.5 s) round to the foreman\'s face as the horse rears; acting: his mouth opens in a yell, his hat flies off; '
 '00:03-00:05 the horse topples backward while the camera rushes in fast and low and swings a fast half-orbit around the falling horse; 00:05-00:09 the camera charges straight into the rolling dust at full speed, then bursts up and out above it, the village turning below. No blood.',
 [('N06_t1', 0.1)])
# 6 THE FINE, THE REVENGE (apricot sunrise)
take('M1', 13, ['prisoner', 'boss'], [
 [0.05, b(C, L), 'Close insert: the stubby pink hand of ' + PR + ' slaps five silver coins on a rough wooden table; behind it his big face grins smugly, gap teeth showing. ' + SUNRISE, 1, 'frisco'],
 [2.4, b(C, E, G), 'Medium shot from behind: ' + PR + ' swaggers out of a dark adobe doorway into the morning light of the plaza, plonking his cream hat back on. ' + SUNRISE, 1, 'frisco'],
 [5.0, b(E, G), 'Wide, low angle: a long line of about eighty cowboys on horseback crests the ridge above the village, black-indigo silhouettes with rifles against a huge apricot sunrise. ', 1, 'frisco'],
 [7.6, b(C, L, G), 'Medium close-up, low angle: ' + BO + ' on horseback on the ridge, chest swelling as he takes a huge breath, eyes narrowed, apricot sky behind. ' + SUNRISE, 1, 'frisco'],
 [9.6, b(C, L, G), 'Close-up, low angle: ' + BO + ' shouting with his mouth hugely open, one long bony finger jabbing straight at the lens. ' + SUNRISE, 1, 'frisco']],
 '00:00-00:02 out of the dust onto the coins: acting: he slaps them down, winks, and sniggers; 00:02-00:04.5 the camera follows him out through the doorway (the door frame passes the lens); 00:04.5-00:06 it cranes up fast over the rooftops to the ridge, more riders appearing; '
 '00:07-00:09 it rushes in on the boss: he inhales, eyes narrowing; 00:09.5-00:11.5 he bellows three words, mouth huge, jabbing his finger at the lens; 00:11.5-00:13 the camera keeps rushing in until his glaring eyes fill the frame, he breathes hard. Nobody fires.',
 [('N07_t2', 0.3), ('COWBOY', 9.95)])   # mouth check of the rendered M1: the shout is open 10.0-12.3 s
# 7 THE SIEGE BEGINS (red afternoon into dusk)
take('S1', 15, ['elfego'], [
 [0.05, b(C, G), 'Medium close-up, tracking sideways: ' + EL + ' sprints toward a tiny pole-and-mud hut, teeth gritted, hat pressed down with one hand, bullets kicking dust. Light: hard red afternoon sun.', 1, 'jacal'],
 [2.0, b(E, G), 'Medium shot: ' + EL + ' dives head first through the low open doorway of the tiny pole-and-mud hut, legs flying. Light: hard red afternoon sun.', 1, 'jacal'],
 [3.3, b(L, G), 'Close-up: a cowboy in a rust shirt and tan hat charges ' + DOOR + ' roaring, rifle raised to smash it. Light: hard red afternoon sun.', 1, 'jacal'],
 [4.6, b(E, G), 'Medium shot on the plank door: a fresh splintered bullet hole in its middle with a thin beam of light; the cowboy in the rust shirt lies still on the dirt in front of it, hat rolling. No blood.', 1, 'jacal'],
 [6.6, b(L, G), 'Close-up along a low adobe wall: three cowboys in tan hats fire rifles at the lens, faces screwed up, flat orange muzzle flashes, smoke. Light: dusk, red sky.', 1, 'jacal'],
 [9.0, b(E, L), 'Close insert: a flaming torch lands on the dirt roof edge of the tiny pole hut, orange flames licking the mud and going out. Dusk.', 1, 'jacal'],
 [11.5, b(E, G), 'Wide: a dynamite blast at one corner of the tiny pole hut at dusk, a huge bright flat-drawn explosion of dust and splinters.', 1, 'jacal']],
 '00:00-00:02 the camera tracks fast beside <Subject 1>, then he dives through the doorway; 00:02.5 the door slams; 00:03-00:04.5 the camera runs fast behind a cowboy who charges the door roaring, then swings fast round to the side as a shot punches through the door from inside and he drops; '
 '00:06-00:08 the camera whips to the firing line: faces grimace, rifles kick; 00:08.5-00:10 a fast whip up to the roof, then a fast orbit around the torch as it lands and the flames fizzle on the mud; 00:10.5-00:12 the camera races fast and low toward the hut corner; 00:12 the dynamite goes off and the blast knocks the camera violently backward, spinning; 00:12.5-00:15 the flash fills the frame while the camera keeps shaking and tumbling back.',
 [('N09_t1', 0.2), ('N10_t2', 6.4)])
# 8 THE TURNING POINT: the one 360 orbit (night, firelight)
take('S3', 12, ['elfego'], [
 [0.05, b(C, E, L), 'Inside the tiny dark hut at night, camera at floor level: close-up of ' + EL + ' lying flat on his belly on the sunken dirt floor (a raised dirt ledge along the wall base above him), revolver ready, calm cold eyes; dozens of thin orange beams of firelight shoot through bullet holes in the walls just above his head. ' + NIGHT, 1, 'inside']],
 '00:00-00:03 dust settles; a fast constant push toward <Subject 1>\'s face at floor level; acting: his eyes track the beams as new holes punch through, a splinter drops on his hat brim and he blows it away. '
 '00:03.5-00:05 the camera whips one full fast 360-degree orbit around him while he stays flat at the centre; at the fastest moment a wall post sweeps across the lens. 00:05-00:07 it lands frontal on his face; '
 '00:07-00:08 he raises the revolver and fires once through a gap in the wall, the flash lighting his face; 00:08-00:12 he lies flat, a tiny smirk, while the camera pushes in fast until the smirk fills the frame. He never stands up.',
 [('N11_t2', 1.2)])
# 9 BREAKFAST, SURRENDER (dawn -> afternoon)
take('D1', 12, ['boss', 'elfego', 'deputy'], [
 [0.05, b(C, L, G), 'Close-up at dawn behind a low adobe wall: ' + BO + ' lifts his nose and sniffs the air, eyes rolling up, puzzled; the scorched bullet-riddled hut blurred behind him. ' + DAWN, 1, 'jacal'],
 [2.0, b(C, L), 'Close insert inside the hut at dawn: a tortilla sizzling on an iron griddle over a small fire, a bony brown hand flipping it, a dented tin coffee pot steaming. ' + DAWN, 2, 'inside'],
 [3.2, b(C, E, L), 'Medium close-up inside the tiny mud hut at dawn: ' + EL + ' sits cross-legged chewing a tortilla, sipping coffee, deadpan, ochre beams through the bullet holes. ' + DAWN, 2, 'inside'],
 [5.6, b(C, E, L), 'Close-up, afternoon: ' + DE + ' at the scorched bullet-riddled plank door of the tiny hut, talking earnestly with open hands. Light: warm afternoon.', 3, 'jacal'],
 [8.4, b(C, E, G), 'Very low angle medium close-up, afternoon: ' + EL + ' steps out through the bullet-riddled plank door of the scorched pole-and-mud hut, both revolvers still on his hips, chin up, a cocky smile, ' + DE + ' beside him. Light: warm afternoon.', 3, 'jacal']],
 '[Shot 1] a fast push-in on his nose; acting: the boss sniffs twice, frowns, his moustache twitches. [Shot 2] At 00:01.95 the camera dives fast through a bullet hole into the hut onto the hand flipping the tortilla; 00:03 the camera pulls back fast and arcs round <Subject 2> chewing, sipping, deadpan, one eyebrow up. '
 '[Shot 3] At 00:05.55 a cut: the camera arcs fast around <Subject 3> as he talks, nods, gestures with open gloved hands; 00:08 the door opens and <Subject 2> steps out with his guns on; the camera pulls back fast and low the whole time, making him a heroic figure. Nobody fires.',
 [('N12_t1', 0.3), ('N13_t1', 5.0)])
# 10 TRIAL AND BOOKEND (warm amber)
take('J1', 15, ['elfego'], [
 [0.05, b(E, G), 'A small 1880s frontier courtroom: two men in shirtsleeves carry ' + DOOR + ', riddled with hundreds of bullet holes, down the aisle toward the lens. ' + AMBER, 1, 'court'],
 [2.4, b(L, G), 'Close-up: three jurors in the jury box lean forward, eyes huge, one with his hand over his mouth, the bullet-riddled door blurred in the foreground. ' + AMBER, 1, 'court'],
 [5.0, b(C, L), 'Close-up: ' + EL + ' seated at the defence table, still WEARING his wide flat-brimmed black hat, short BLACK hair, exactly the face from his sheet, breaking into a relieved boyish grin, hands flat on the table. ' + AMBER, 1, 'court'],
 [8.0, b(E, G), 'Medium shot, frontal, centred: ' + DOOR + ', loose, propped upright before the jury box, riddled with hundreds of small round bullet holes, thin beams of window light through them. ' + AMBER, 1, 'court'],
 [12.0, b(C, L), 'Extreme close-up of one round bullet hole in the plank door; through it, close behind the door, one calm heavy-lidded dark eye of ' + EL + ' looks straight into the lens. ' + AMBER, 1, 'court']],
 '00:00-00:02 the camera pulls back fast ahead of the men carrying the door; 00:02-00:04.5 it whips to the jurors and tracks fast along the jury box: acting: they gasp, one covers his mouth, one counts holes with a finger; 00:04.5-00:07.5 whip to <Subject 1>: he grins and exhales, his black hat stays ON his head the whole time; '
 '00:07.5-00:15 one fast, constant, perfectly linear push into the door and into one hole near its middle, never stopping, as ONE calm dark eye behind it (only the eye, never a whole face) fills the hole, looks into the lens and blinks once.',
 [('N14_t2', 0.2), ('N15_t1', 5.2), ('N16_t1', 8.0)])
for tk in T:
    tk['map'] = '%.3f:0.000,%.3f:%.3f' % (tk['t0'], tk['t1'], tk['dur'])
    tk['in'] = 'cut'; tk['dir'] = 1; tk['narration'] = ''
    assert all(tk['t0'] <= p[0] < tk['t1'] for p in tk['pins']), tk['name']
S = dict(voice=None, resolution='768P', image_resolution='1K', look=LOOK, retime_flow=False,
  world='Setting: New Mexico Territory in 1884: a tiny Hispanic farming village (Frisco) in a mountain valley of pines and red rock, flat-roofed adobe houses, dusty plazas. The villagers are Hispanic New Mexicans with olive and tan skin; the cowboys are rough Texas ranch hands with ruddy sunburnt skin. Every character is drawn in the bold caricature of the reference sheets: very big heads, big expressive faces and hands. Never write any readable text, numbers or logos anywhere in the picture.',
  characters={n: CH[n]['desc'] for n in CH},
  locations={
   'frisco': 'the dusty plaza of a tiny Hispanic farming village in 1880s New Mexico: flat-roofed tan adobe houses, one with a BLUE wooden door (landmark), strings of red chiles, a small adobe chapel with a bell gable, a big cottonwood tree, a well, pine mountains and red rock cliffs behind.',
   'jacal': 'a jacal at the edge of that village: a tiny one-room hut of rough upright wooden poles set in the ground and plastered with cracked brown mud, a flat dirt roof, a small mud chimney, one low single plank door of grey weathered boards (landmark); around it open dusty ground, a low adobe wall and two old wagons, pine mountains behind.',
   'inside': "inside that tiny jacal, at night: a cramped single room only about three by four metres, a low ceiling of round poles just above a standing man's head, walls of rough upright poles with cracked brown MUD plaster between them (no planks), the packed dirt floor dug a foot and a half below the ground outside (a raised dirt ledge along the base of the walls, two dirt steps up to the threshold), exactly ONE low plank door, no windows, a small rounded mud fireplace in one corner with an iron griddle and a dented tin coffee pot; deep indigo darkness, thin orange light through holes and gaps.",
   'court': 'a small frontier courtroom of the 1880s: plain wooden plank walls, a raised judge\'s bench, a wooden railing, a jury box with twelve seats on the right, a defence table, rows of wooden benches, tall windows on the left with warm low light, a wooden floor.'},
  takes=T)
json.dump(S, open(os.path.join(H, 'story.json'), 'w'), indent=1)
close = sum(1 for tk in T for p in tk['pins'] if any(k in p[2][:40].lower() for k in ('close', 'insert')))
for tk in T: print('%-3s %6.2f-%6.2f  %2d s  %d keys  vo %s' % (tk['name'], tk['t0'], tk['t1'], tk['dur'], len(tk['pins']), tk['vo']))
print(len(T), 'takes,', sum(len(t['pins']) for t in T), 'keyframes,', now[0], 's of picture; close keyframes', close)
