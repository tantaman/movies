# The Keeping

[Watch the film](../../../renders/001-haru/release/The-Keeping.mp4) · [Open the screening page](../../../renders/001-haru/release/Review.html) · [Open the Blender edit](../../../renders/001-haru/release/The-Keeping.blend) · [English captions](../../../renders/001-haru/release/English.srt)

6 minutes 28 seconds · 1920 × 1080 · 24 fps · 48 kHz stereo · 9 chapters

This narrated adaptation of [Haru’s story](../story/original.md) uses 63 Blender cameras. The edit evaluates 9,312 frames, including title, credits and two seconds of black. The [opening](../../../renders/001-haru/release/Opening.mp4) runs through childhood. The shorter [prediction](../../../renders/001-haru/release/Prediction.mp4) includes the call, Haru’s prediction, the reply and the gift of the plum. The [rain sequence](../../../renders/001-haru/release/Crossing.mp4) follows Haru through the square and the first missed replies.

## Watching and giving notes

Start with the MP4 and headphones. The first two calls deliberately sound the same. English subtitles are optional. They describe the changing sound without naming the next colour.

For a second viewing, open **Review.html** in the same folder as **The-Keeping.mp4**. It uses local media and requires no server. Jump by chapter or thumbnail. Use comma and period to step through frames and N to mark a note. The page shows elapsed minutes, seconds and frames, along with the one-based shot frame. **Download notes** saves a text file with both the local frame and the Blender edit frame. Keep that copy, as browser storage for local files varies. The [shot list](../../../renders/001-haru/release/shots.csv) also works in a spreadsheet. In the CSV, edit frame numbers include the last frame of each shot. The timecode out points to the first frame after the cut.

| Film time | Listening cue |
| --- | --- |
| 1:07.500 | The call lands in a break in the narration. |
| 1:08.500 | Haru’s prediction appears in the captions. The spoken line ends about 0.77 seconds before the light. |
| 1:11.000 | The red lamp comes on for 12 frames. Each of the nine visible replies starts 3.5 seconds after its call. |
| 2:41.000 | Haru crosses the square. The first missing reply falls during the camera move toward the panel. |
| 4:58.500 | The final call. The world stays audible after the box falls silent. |

## Move the edit to another machine

Extract the [portable project](../../../renders/001-haru/release/The-Keeping-project.zip) to a new folder. It includes the finished movie, the screening page, the timeline, 63 packed shot projects, the graded clips, six WAV files and the source files. The raw frame sequences can be regenerated. Open `renders/001-haru/release/The-Keeping.blend` with its neighbouring folders in place. You can start editing immediately.

To revise a camera in this copy, make a backup, save the changes in the shot's `scene.blend` and run the commands below from the extracted project root. The first renders the changed shot. The second treats all graded clips as authoritative, creates a fresh timeline and movie, and runs verification. Save any manual recut separately.

```sh
python3 films/001-haru/feature/release.py --only guess --saved --replace
python3 films/001-haru/feature/release.py --from-cuts
```

After finishing, run `python3 films/001-haru/feature/archive.py --project` to create a new portable copy. It checks the film, timeline, camera projects, clips, captions and audio against the last verification. Each archive includes a SHA256SUMS file.

## Rebuild from source

The [source archive](../../../renders/001-haru/release/The-Keeping-source.zip) contains the release scripts, original story, face and hand textures, and recorded performances. Extract it and run the same commands as in this repository. To package the current sources alone, run `python3 films/001-haru/feature/archive.py`.

Use Python 3.9 or later, Blender 5.3, FFmpeg with libx264 and ffprobe. The default macOS install provides Blender’s Python 3.13 with NumPy. Override `BLENDER` and `NUMPY_PYTHON` for a different installation. The title and credit fonts use Baskerville when available. Run the following from the repository root.

```sh
python3 films/001-haru/feature/release.py --prepare
python3 films/001-haru/feature/release.py --status
python3 films/001-haru/feature/release.py
python3 -m unittest discover -s tests -v
```

The first command is optional. It builds missing 3D sources, cast collections and audio without rendering the earlier studies. The full command renders the cameras, encodes the cut, builds the Blender edit and verifies delivery. Expect many hours of CPU work for a clean render. Run it again to resume. The builder checks dimensions and the final PNG chunk and sets aside incomplete files before resuming. Outputs live in `renders/001-haru/release/`, outside Git. Keep an archive of manual edits and approved exports.

## Change a performance

Find the key in the shot list or run `python3 films/001-haru/feature/plan.py`. The example below previews the prediction at two frames, replaces its complete take and then rebuilds a finished edit from the available sequences.

```sh
MODE='check 25 115' sh films/001-haru/feature/shoot.sh guess
python3 films/001-haru/feature/release.py --only guess --replace
python3 films/001-haru/feature/release.py --finish
```

- **Preview** with `check` for half resolution or `proof` for full resolution. Stills go into `release/preview/`. Use `MODE=build` to generate a camera project without rendering frames. This replaces that generated project.
- **Edit in Blender** by opening a shot such as [guess/scene.blend](../../../renders/001-haru/release/guess/scene.blend). Source frames begin at 1. Each scene has an active camera, packed image textures, and edit ranges in the scene properties. Save a separate backup, then save the edited scene in place. Run `python3 films/001-haru/feature/release.py --only guess --saved --replace` to use the saved scene. Omit `--saved` to regenerate the scene from Python.
- **Recast** with `--prepare --recast` after changing shared face or garment settings. Rerender all affected cameras with `--only ... --replace`. Completed frames remain cached until explicitly replaced.
- **Remix** with `--finish --remix` after a sound edit. Use `--prepare --remix` if the film is still rendering. A timing change in [edit.py](edit.py) can also require retiming cameras, lamps and captions. Rebuild any affected takes before finishing.
- **Regrade** by editing [grade.py](grade.py). With the raw frames on disk, run `HARU_RELEASE=1 python3 films/001-haru/feature/assemble.py --ready --force`, then run `release.py --finish`. This avoids reshooting the 3D scenes.
- **Recut** in [The-Keeping.blend](../../../renders/001-haru/release/The-Keeping.blend). Save a copy beside the original. Keep its `cut/` and `stems/` folders with it. Each movie strip has a relative `source_project` property. Channel 1 has graded clips. Channel 2 plays the mastered mix. Mute it and unmute channels 3–7 for narration, music, box, atmosphere and Foley. These stems precede the master fades and limiter.
- **Export a hand edit** with Blender’s **Render → Render Animation**. The default writes a stereo H.264 MP4 under `exports/` beside the edit. A manual render needs its own captions and chapters. Command-line finishing reconstructs the original timeline from source.

## Picture and sound sources

[edit.py](edit.py) defines 59 story beats. [plan.py](plan.py) divides the plum, the drawings and the crossing into additional camera cuts. [exposure.py](exposure.py) evaluates continuous motion at 24 fps and preserves stepped lamp changes. The lights, cameras, people, trees, snow, rain, water and steam are part of the 3D scenes. FFmpeg supplies grading, fades, encoding, chapters and captions.

For faster movements, Cycles samples the moving geometry during a fraction of each frame. The shutter settings for the walk, broom strokes, drawings and hand gestures live in [exposure.py](exposure.py). The lamp shots use discrete exposures so the lights never appear early.

The [lamp shader](box.py) keeps the curved surface reflective during each half-second flash. The light falls off toward the rim and spills onto the other lens. Each pulse takes two frames to reach full brightness and fades over its last two frames. The colour pass works in RGB before conversion to limited-range Rec. 709. The night and dusk curves retain shadow detail in clothing, rain and the timber walls.

The [adult walk](../README.md) anchors the body proportions. [posture.py](posture.py) adapts the same rig to planting and the final reach. Young faces have their own cheek, jaw and eyelid profiles in [face.py](../production/face.py). [family.py](family.py), [acting.py](acting.py), [lips.py](lips.py) and [eyelids.py](eyelids.py) stage close performances. The generated [face and hand references](../art/face/) supply textures for modeled surfaces. Dialogue stays with a single narrator. Gestures and mouth shapes are keyed, and hair and cloth motion is selective. Wide shots and close-ups use different levels of model detail.

The [recordings](../sound/performance) contain 19 ElevenLabs narration takes in the voice The Listener and two instrumental cues. [mix.py](mix.py) edits the takes, including the pause in the prediction. [timbre.py](timbre.py) shapes the two wooden sounds. [weather_sound.py](weather_sound.py) times the footsteps, broom, stick drawing in soil, page turn and clothing to the performances. It takes the seven foot contacts from the [walk study](../edit/crossing.json). The feature uses its own calls and delay in [edit.py](edit.py). All audio rebuilds work offline. No account credentials are needed.

## Delivery checks

[Verification results](../../../renders/001-haru/release/verification.json) include the MP4 checksum, packet timing, decoded frame changes by shot, lamp exposure counts, caption checks, stereo mix measurements and the gap before the prediction’s reply. Every decoded picture is matched to its graded source frame. Each excerpt gets separate audio and lamp checks. The Blender checks reload every project, measure the walking rig and hand contacts, check the strip links, and render [the reply from the saved edit](../../../renders/001-haru/release/preview/editor.png). The final encode uses H.264 video, AAC stereo and a selectable English text track. To rebuild only the local screening page and CSV from that MP4, run `python3 films/001-haru/feature/review.py`.

The sound check measures how the balance between upper frequencies and the lower wooden resonance changes in the delivered AAC track. The first two calls have nearly the same balance. The difference grows through the scholar’s visit and recedes after the lights go dark. These measurements describe the recording. Listeners will hear the distinction at different points.

A separate test renders five seconds of the saved Blender edit across the prediction and the cut to the lamp. It compares the exported pictures to the two graded clips and the soundtrack to the master WAV. The results appear under `blender_edit` in the verification file.

## Previous 540p cut

[Play the film](../../../renders/001-haru/feature/The-Keeping.mp4) · [Edit in Blender](../../../renders/001-haru/feature/The-Keeping.blend) · [English captions](../../../renders/001-haru/feature/English.srt) · [Read the original](../story/original.md)

6 minutes 28 seconds · 960 × 540 · 24 fps · stereo

Haru hears two words where the village hears one. Listen for the texture of the wooden resonance as it fades. Until the summer crossing the light answers 3.5 seconds after each call. In [the prediction](../../../renders/001-haru/feature/Prediction.mp4), the box sounds during a pause in the narration. Haru finishes his prediction before the red light comes on. After the summer crossing the difference gradually recedes for us, even as Haru continues to hear it. The last call begins at 4:58.5.

### Production

All picture shots originate in Blender Cycles. The village scenes use stylized supporting figures and procedural sets. The adult close-ups use the portrait mesh with a packed skin texture. Haru's crossing plays at 24 animated frames per second. The other shots are animated on twos, with each distinct pose held for two frames at delivery. The cameras and performances are keyed, with no motion capture. Snow, rain, dust, vignette and fades are added during finishing.

The adapted script is read by the ElevenLabs voice The Listener narrator. Quoted dialogue stays with the storyteller. The two instrumental cues are also from ElevenLabs. The film uses locally stored Opus recordings in [performance](../sound/performance), so a rebuild does not call ElevenLabs. The [box sound](timbre.py) uses filtered noise with a shared low resonance. [The mix](mix.py) trims the original timing reference from take 1 and opens a pause in take 2. The earlier [animatic](../../../renders/001-haru/master/The-Keeping.mp4) remains available.

### Rebuild

From the repository root on macOS with Blender 5.3, Python 3, FFmpeg including libx264, and ffprobe, run

```sh
sh films/001-haru/feature/build.sh
```

The scripts use Blender's bundled Python for NumPy. Set BLENDER and NUMPY_PYTHON to override the default paths. The title cards use Baskerville on macOS. A clean build can take hours on CPU. A completed camera sequence is reused by default. The build replaces generated edits and audio. Save manual changes separately.

- [edit.py](edit.py) defines 59 shots, 19 narration starts and the box calls. [narration.json](narration.json) holds the script and measured take lengths.
- [players.py](players.py), [set.py](set.py) and [elder.py](elder.py) stage the family, village and final visit. [portrait.py](portrait.py) animates the close-ups. [box.py](box.py) animates the lens materials in the rain scene.
- Each shot folder under renders/001-haru/feature contains its own scene.blend and PNGs. The crossing uses the [three original camera projects](../README.md). The separate shot files are useful for changing a pose or camera.
- [mix.py](mix.py) writes 48 kHz WAV stems and approximate English captions. [assemble.py](assemble.py) checks the PNGs, grades each shot, writes chapter markers and subtitles, and decodes the complete MP4 before publishing it.
- [sequencer.py](sequencer.py) builds the Blender edit with relative paths. Keep the cut and stems folders together with the project. Channel 2 contains the mastered mix. To remix, mute it and unmute channels 3 through 6. The individual stems precede the master limiter.

### Revise a shot

From this folder, preview the midpoint, replace the full shot, then refresh the master.

```sh
MODE=check sh run.sh scholar
sh run.sh scholar
python3 assemble.py --force
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P sequencer.py
```

Rebuild the audio with Blender’s bundled Python running mix.py after moving any sound or changing shot lengths. If ANSWER_DELAY changes, render gift, lesson, red, knowing and argument again and run verify_lights.py after encoding. To revise the crossing, use the [Haru production instructions](../README.md) first. Changes made directly in the sequencer are local to that project and should be saved under a different name before a command-line rebuild.

### Village lighting study

Run `sh valley.sh` from this folder to build [Valley.blend](../../../renders/001-haru/feature/lookdev/Valley.blend) and render [the midpoint](../../../renders/001-haru/feature/lookdev/Valley.png) in Cycles at 1920 × 1080. The seven-second camera move uses the opening shot clock. This is a separate study with static foliage and water. It leaves the released edit untouched. The distant ridges use silhouettes, and the haze uses a distance-based shader. Keep the camera on the field side of the village.

### Prediction portrait study

Run `sh family.sh motion` in this directory once the film mix and red close-up are built. With no argument the script generates only the two editable scenes and test frames. Run `python3 family_edit.py` to reassemble existing renders. Files are isolated under [lookdev](../../../renders/001-haru/feature/lookdev). The release and its shot cache stay unchanged.

The [two frontal references](../art/face/family.png) were generated for the skin material. [family.py](family.py) maps the two halves to separate animated head meshes using the shared [portrait builder](../production/face.py). The age-specific settings are selected only during the study. Both scenes pack the texture. Hair, lashes, irises, eyelids and garments are geometry. These are close-up rigs with no lower body or dialogue articulation.

The [13-second study](../../../renders/001-haru/feature/lookdev/Prediction.mp4) covers 01:04–01:17. It uses the master mix and existing lamp close-up between new portraits. The narrator speaks the quotation. The grandfather's expression replaces the plum handoff in this study.
