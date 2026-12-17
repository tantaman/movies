# The Keeping · Haru · Film 001

[Watch The Keeping](../../renders/001-haru/release/The-Keeping.mp4) · 6m 28s · 1920 × 1080 · 24 fps

[Screening notes](../../renders/001-haru/release/Review.html) · [Blender edit](../../renders/001-haru/release/The-Keeping.blend) · [Production guide](feature/README.md) · [Original story](story/original.md)

The release is a narrated adaptation. The [prediction](../../renders/001-haru/release/Prediction.mp4) follows five-year-old Haru through the pause before the answer. The [opening](../../renders/001-haru/release/Opening.mp4) continues to the children's drawings. The remaining sections document the earlier studies that led to the film.

## Haru at 38

[Full-body walk](../../renders/001-haru/crossing/Haru.mp4) · [Six views](../../renders/001-haru/crossing/Haru-views.png) · [Reusable Blender character](../../renders/001-haru/crossing/Haru-38.blend)

Open the character file and play frames 1–108 at 24 fps. It opens on the settled pose. In another project, append the collection **Haru • 38 • cedar**. This brings in the clothed character, load and walk action. The studio lights, camera and floor stay behind. To reposition the performance, parent every top-level object in the collection to a single Empty, keeping the transforms. Move the Empty so the rig, skinned garments and their bind positions stay together. See [posture.py](feature/posture.py) for the placement used in the fields and the final visit.

- In Pose Mode the **Fingers**, **Gaze** and **Carry** bone collections handle the grip, line of sight and bundle. Enable viewport overlays to see the bones. The body motion is baked on the other bones. Duplicate the action before editing it.
- On **Face • forehead to mandible**, use the Blink, Brow lift, Brow pinch, Mouth corners and Lip press shape keys. The eyelash movement is timed to this walk’s blink. For another performance, retime the wet margins and lashes with the blink.
- The walk uses seven foot contacts in [crossing.json](edit/crossing.json). Edit [crossing_motion.py](production/crossing_motion.py) for ground positions, heel and toe rotation and pelvis travel. [haru_rig.py](production/haru_rig.py) solves the arms and knees and weights the clothing. [finishing.py](production/finishing.py) adds the finger, eye and expression controls to the published character.

Build from the repository root with Blender 5.3, FFmpeg and Python 3.

```sh
python3 films/001-haru/production/build_haru.py
python3 -m unittest discover -s tests -v
```

Use `--reshoot` to replace the underlying studio walk after changing the body or timing. Publishing always rebuilds the character file and model sheet. Save manual edits under a different name. [check_haru.py](production/check_haru.py) evaluates the posed joints and feet on every frame. The tests cover contact and reach. Review the walk visually for balance, timing and intersections.

For a performance reference, record a fixed three-quarter view at waist height, keeping both sandals, head and the ground visible. Start walking before entering frame, carry a soft bundle over one shoulder, then look down toward an off-camera sound and come to rest. Keep two seconds of stillness after the last step. Use a second side view if available. Match the reference’s foot contacts and shoulder movement before refining fingers or facial motion.

## Dusk crossing · Blender animation study

[Play the 12-second scene](../../renders/001-haru/crossing/Crossing.mp4) · [Open the Blender edit](../../renders/001-haru/crossing/crossing.blend)

Haru slows when the box speaks. We stay in the square until the first reply is overdue. The second word plays over the lenses. For the third we watch his eyes. All 288 frames come from Cycles at 960 × 540 and 24 fps. The portrait uses a painted photographic skin texture on a sculpted mesh. The scene has no voiceover or score.

| Frames | Project | Animation |
| --- | --- | --- |
| 1–108 | [Walk](../../renders/001-haru/crossing/walk_v2.blend) | Planted sandals, bent knees, a moving shoulder load, a turn and a tracking camera |
| 109–180 | [Box](../../renders/001-haru/rain/approach.blend) | A slow camera approach with focus tracking the unlit panel |
| 181–288 | [Reaction](../../renders/001-haru/crossing/reaction.blend) | A shift of gaze, a breath, a blink and a second look |

The camera setups use separate sets. The portrait has a simplified shoulder bundle and a shallow background. The sleeves, coat hem and trousers deform with the skeleton. Cloth and hair have no independent simulation. The hand holds a fixed grip in this performance. The published character adds separate finger and gaze controls. The portrait is suited to a closed mouth and small expressions. Dialogue needs a jaw, mouth interior and lip shapes. These are the main limits on realism in this study.

Run from the repository root with Blender 5.3, Python 3, FFmpeg and ffprobe.

```sh
python3 films/001-haru/production/build_crossing.py
open renders/001-haru/crossing/Crossing.mp4
```

The build reuses complete PNG sequences and regenerates the stereo mix, Blender edit and MP4. Use `--edit-only` to require existing frames, or `--reshoot` to replace both character shots. Save manual changes under another name first. For individual poses, pass the shot name and local frames directly to Blender.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b renders/001-haru/face/haru.blend --python-exit-code 1 -P films/001-haru/production/crossing.py -- walk 14 55 90
```

[Timing](edit/crossing.json) controls the footfalls and box calls. The sequencer uses relative paths to the PNG sequences and three WAV stems. Keep the rain and crossing folders together. The Blender edit can be adjusted interactively. The command-line MP4 export reads the source timing and mix directly, so export manual changes from Blender before rebuilding.

## Animatic

[Watch the animatic](../../renders/001-haru/master/The-Keeping.mp4) · [Timed text](../../renders/001-haru/master/transcript/The-Keeping.srt) · [Original story](story/original.md)

The first cut runs 6 minutes 49½ seconds. Headphones help with the two words. The 65 shots combine generated stills, weather passes, Cycles inserts and two animated shots at dusk. Haru’s portrait model is still a study. Expect some variation between the drawn-out holds on his face and the 3D turn. The film tells the story through on-screen text and a synthesized stereo score, without spoken narration.

## Build the animatic

From the repository root on macOS with Blender 5.3, Swift with AppKit, Python 3, FFmpeg with libx264 and ffprobe, run

```sh
sh films/001-haru/cut/build.sh
open renders/001-haru/master/The-Keeping.mp4
```

The script uses Blender’s bundled NumPy. Set BLENDER and NUMPY_PYTHON for other installation paths. Source artwork is included. The build runs offline. Outputs live under renders/001-haru and are excluded from Git. Save any hand edits elsewhere before rebuilding. Set RESHOOT=1 to replace cached Blender scenes and photography.

Edit [timeline.py](cut/timeline.py) for shot lengths, words and text. Each word sets its onset in seconds, its identity (a for green, b for red) and how clearly we hear the difference. A reply starts 18 frames later and lasts 12 frames. After the summer cut the lights stay dark and the distinction gradually fades. The box falls silent before the final morning.

The master folder contains a 1280 × 720, 24 fps MP4 with seven chapters, a separate text transcript, editable look.blend, and 48 kHz WAV files for ambience, music, box and mix in stems. After replacing a plate with identical timing, run `python3 films/001-haru/cut/edit.py reply --assemble` with the affected shot keys in place of reply. Run the full build for timing changes.

## Early development

[Opening screenplay draft](story/opening.md) · [Hearing study](../../renders/001-haru/hearing/review.mp4)

## Hearing study

Five views compress a lifetime into 48 seconds. Listen for the moment when you can predict the next light. Then see how long that certainty survives. The test deliberately includes consecutive repeats of the same word so simple alternation cannot solve it.

## Original listening test

Can the audience miss the light before anyone tells them it has gone out?

Hold on the lacquered box and its stone at dusk. The same two synthesized syllables play twice. Only the first pair receive a reply. Let the air continue through the final hold. Listen once facing away from the screen, then watch. If the distinction is obvious from the next room, bring the vowel sounds closer together.

The test compresses decades into sixteen seconds. In the film nobody witnesses the failure. Haru discovers it after it has already happened. Keep the two sounds ambiguous in the finished mix. The exact repetition here is a controlled comparison.

## Proposed sequence map

| Sequence | Picture | Listening perspective |
| --- | --- | --- |
| Arrival | Monk, carrying chest, elders at the stone. Cut through two winters to sandals. | Introduce the voice as incidental village noise. |
| Childhood | Veranda framed by plum trees. At four, green. At five, grandfather's plum. At seven, the horse beside the two marks. | Gradually make room for the distinction. |
| Work | At eleven he stops explaining. Match hands fitting a beam to hands in a basin. | Let the answer come from behind him. Establish Shizu's evening song. |
| Scholar | Stay behind the crowd. Hold on the scholar's glance past the light and Haru's small nod. | His explanation continues over the answer. |
| Thirty-eight | Kindling shifts against Haru's shoulder. A neighbor greets him. | Keep the voice at its familiar level. Leave the reply absent. |
| The long winter | Broom pauses, resumes. Predawn wakefulness. | Let the audience wonder whether memory has supplied a difference. |
| Inheritance | Echo the grandfather's gesture. Haru waits for his son to finish speaking. | Give the boy the time that nobody gave Haru. |
| Last year | His hand on the lid, plum shadows crossing his feet. Shizu takes his hand. | No more box. Keep the wind and end with the offer of tea. |

## Approved visual direction · A

[Cinematic realism](art/realism.png) is the visual reference for the film. Use the Blender stand-ins to plan framing, movement and sightlines.

- Keep Haru recognizable across decades through his eyes, cheekbones and the way he turns to listen. Let age show in posture, skin and hands.
- Frame the square through the gap in the plum trees. Give the houses different rooflines and wear. Leave the box small enough for the village to overlook.
- Use worn indigo, faded persimmon, weathered timber and chipped lacquer. At dusk, let the last daylight on Haru’s face compete with the warmth of the paper screens.
- Keep the light failure quiet. Hold the shot through the expected reply. Let Haru’s interrupted movement carry the realization.

## Original brief for the crossing

Start with Haru at thirty-eight, carrying kindling at dusk. Compare a close view of his face and a wider view of him beside the stone against the lower-left frame of the board. Check whether his pause reads without dialogue, a change in lighting or a musical cue. Keep the exact likeness, region, period, wardrobe and prop details open for review.

## Art review 01

[Open the gallery](../../renders/001-haru/film/review.html). Study 01 is the approved AI-generated concept board. The remaining images are Blender layout and character studies.

To regenerate the studies from the repository root on macOS, run the following commands. A mood can be followed by a shot name to isolate one view, for example `gold family`.

```sh
for mood in gold winter dawn dusk; do
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P films/001-haru/production/shoot.py -- "$mood" || break
done
python3 films/001-haru/production/gallery.py
```

## Art review 02 · Haru at thirty-eight

[Watch the dusk study](../../renders/001-haru/dusk/review.mp4) · [Wide](art/dusk/wide.png) · [Insert](art/dusk/box.png) · [Reaction](art/dusk/haru.png) · [Blender layout](../../renders/001-haru/dusk/blocking.blend)

The cut uses three generated stills with the box and village sound tracks. Haru hears both words clearly. At 24 fps they start on frames 39 and 155. At frames 57 and 173, when the corresponding lights would have appeared, hold on the unlit lenses. The first loss is the answer. His uncertainty about what he hears comes later.

The separate Blender scene uses the same [timing sheet](edit/dusk.json), three cameras, packed sound, a rough weight shift and two head turns. The stand-in has no walk cycle or facial rig. The generated images are lighting and character references, independent of that scene. For production continuity, remove the stray blossoms in the summer wide and match the wear and lens spacing on the box across shots.

Run `python3 films/001-haru/production/dusk.py` from the repository root for the cut, or append `--stage` to regenerate the blocking file and camera checks too. Save manual Blender changes separately before rebuilding.

## Art review 03 · The box after rain

[Compare the still and the Cycles render](art/rain-review.html) · [Box scene](../../renders/001-haru/rain/rain.blend) · [Camera move](../../renders/001-haru/rain/approach.mp4) · [Animated scene](../../renders/001-haru/rain/approach.blend)

Both cameras photograph one procedural set. The reference image appears only in the comparison page. The scene contains no image textures. The road, tree silhouettes, and window highlights beyond the stone serve these close camera angles. The older village layout still uses its original lightweight box.

| Command from the repository root | Result |
| --- | --- |
| `python3 films/001-haru/production/build_rain.py draft` | Two 960 × 540 lighting tests |
| `python3 films/001-haru/production/build_rain.py stills` | Two 1920 × 1080 renders and the editable scene |
| `python3 films/001-haru/production/build_rain.py motion` | Use the existing scene to render the 3-second move at 24 fps |
| `python3 films/001-haru/production/build_rain.py all` | Rebuild the stills and motion test |

Use Save As before changing a generated project by hand. Run the motion build with the insert camera active. The camera and focus distance animate. The water beads and objects stay still. The half-resolution motion test uses six samples per frame for review, so judge fine material detail on the full-resolution stills.

In the Blender Outliner, isolate the numbered collections to inspect materials and scenery. The two glass materials expose emission strength for the earlier scenes. Both remain at zero during this shot. The cool highlights come from the sky.

## Art review 04 · Haru at thirty-eight

[Three-quarter dusk view](../../renders/001-haru/face/dusk.png) · [Front](../../renders/001-haru/face/front.png) · [Side](../../renders/001-haru/face/profile.png) · [Editable head study](../../renders/001-haru/face/haru.blend)

The [dusk concept](art/dusk/haru.png) guided the identity. The [straight-on portrait](art/face/haru-38.png) was generated from that concept for texture mapping. It is packed into the Blender scene. The script constructs a head from cross sections and local facial contours, with open eyelids around separate eye surfaces. Hair, wisps, brows and stubble use curve geometry. All three cameras share this head.

Use the Outliner to find **Haru • head** and the two **Gaze** objects. Small rotations work for testing sightlines. The neck, coat and load are separate staging geometry. The eyelids and lips are static. Inspect the cheek by the ear in the side camera for stretched texture, and check the lid margins whenever changing the gaze. Some shadow is present in the portrait itself. A production model will need cleaned skin maps, edge loops for expression changes and an eyelid rig.

Run from the repository root with Blender 5.3. Save any manual edits under another filename before rebuilding.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P films/001-haru/production/face.py --
```

Append `draft single` after the double dash for a quick dusk preview. Drafts leave the full-size outputs and editable scene intact.
