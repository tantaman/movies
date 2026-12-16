# The Keeping

[Play the film](../../../renders/001-haru/feature/The-Keeping.mp4) · [Edit in Blender](../../../renders/001-haru/feature/The-Keeping.blend) · [English captions](../../../renders/001-haru/feature/English.srt) · [Read the original](../story/original.md)

6 minutes 28 seconds · 960 × 540 · 24 fps · stereo

Haru hears two words where the village hears one. Listen for the texture of the wooden resonance as it fades. Until the summer crossing the light answers 3.5 seconds after each call. In [the prediction](../../../renders/001-haru/feature/Prediction.mp4), the box sounds during a pause in the narration. Haru finishes his prediction before the red light comes on. After the summer crossing the difference gradually recedes for us, even as Haru continues to hear it. The last call begins at 4:58.5.

## Production

All picture shots originate in Blender Cycles. The village scenes use stylized supporting figures and procedural sets. The adult close-ups use the portrait mesh with a packed skin texture. Haru's crossing plays at 24 animated frames per second. The other shots are animated on twos, with each distinct pose held for two frames at delivery. The cameras and performances are keyed, with no motion capture. Snow, rain, dust, vignette and fades are added during finishing.

The adapted script is read by the ElevenLabs voice The Listener narrator. Quoted dialogue stays with the storyteller. The two instrumental cues are also from ElevenLabs. The film uses locally stored Opus recordings in [performance](../sound/performance), so a rebuild does not call ElevenLabs. The [box sound](timbre.py) uses filtered noise with a shared low resonance. [The mix](mix.py) trims the original timing reference from take 1 and opens a pause in take 2. The earlier [animatic](../../../renders/001-haru/master/The-Keeping.mp4) remains available.

## Rebuild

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

## Revise a shot

From this folder, preview the midpoint, replace the full shot, then refresh the master.

```sh
MODE=check sh run.sh scholar
sh run.sh scholar
python3 assemble.py --force
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P sequencer.py
```

Rebuild the audio with Blender’s bundled Python running mix.py after moving any sound or changing shot lengths. If ANSWER_DELAY changes, render gift, lesson, red, knowing and argument again and run verify_lights.py after encoding. To revise the crossing, use the [Haru production instructions](../README.md) first. Changes made directly in the sequencer are local to that project and should be saved under a different name before a command-line rebuild.

## Village lighting study

Run `sh valley.sh` from this folder to build [Valley.blend](../../../renders/001-haru/feature/lookdev/Valley.blend) and render [the midpoint](../../../renders/001-haru/feature/lookdev/Valley.png) in Cycles at 1920 × 1080. The seven-second camera move uses the opening shot clock. This is a separate study with static foliage and water. It leaves the released edit untouched. The distant ridges use silhouettes, and the haze uses a distance-based shader. Keep the camera on the field side of the village.

## Prediction portrait study

Run `sh family.sh motion` in this directory once the film mix and red close-up are built. With no argument the script generates only the two editable scenes and test frames. Run `python3 family_edit.py` to reassemble existing renders. Files are isolated under [lookdev](../../../renders/001-haru/feature/lookdev). The release and its shot cache stay unchanged.

The [two frontal references](../art/face/family.png) were generated for the skin material. [family.py](family.py) maps the two halves to separate animated head meshes using the shared [portrait builder](../production/face.py). The age-specific settings are selected only during the study. Both scenes pack the texture. Hair, lashes, irises, eyelids and garments are geometry. These are close-up rigs with no lower body or dialogue articulation.

The [13-second study](../../../renders/001-haru/feature/lookdev/Prediction.mp4) covers 01:04–01:17. It uses the master mix and existing lamp close-up between new portraits. The narrator speaks the quotation. The grandfather's expression replaces the plum handoff in this study.
