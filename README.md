# Movies

[Watch The Keeping](renders/001-haru/release/The-Keeping.mp4) · 6m 28s · 1080p · 24 fps

[Review by shot](renders/001-haru/release/Review.html) · [Blender edit](renders/001-haru/release/The-Keeping.blend) · [Production notes](films/001-haru/feature/README.md)

[Portable Blender project](renders/001-haru/release/The-Keeping-project.zip) · [Source archive](renders/001-haru/release/The-Keeping-source.zip)

[Inspect Haru’s walk](renders/001-haru/crossing/Haru.mp4) · [Model](renders/001-haru/crossing/Haru-38.blend) · [Six views](renders/001-haru/crossing/Haru-views.png)

[Watch the animated dusk crossing](renders/001-haru/crossing/Crossing.mp4) · 12s · Blender Cycles

[Watch The Keeping animatic](renders/001-haru/master/The-Keeping.mp4) · 6m 49.5s · [Production notes](films/001-haru/README.md)

First production · [Haru](films/001-haru/README.md) · [Original story](films/001-haru/story/original.md)

## Build the film

From the repository root, run the commands below. A full build renders 9,312 frames in Blender Cycles. The driver reuses completed frames and works offline with the recorded narration and music. The [production guide](films/001-haru/feature/README.md) covers prerequisites, scene edits, sound and verification.

```sh
python3 films/001-haru/feature/release.py --status
python3 films/001-haru/feature/release.py
```

## Run the original listening test

From the repository root, use Python 3.9+, Blender (tested with 5.3.1), FFmpeg with libx264, and ffprobe. No Python packages are required. Set BLENDER to the executable path if Blender is outside PATH and /Applications.

```sh
python3 studio/run.py doctor
python3 studio/run.py review
open renders/001-haru/listening/review.mp4
```

The default shot is equivalent to passing `--film 001-haru --shot listening`. Each build replaces generated files in its own output folder. Save manual edits under a separate name outside renders before rebuilding.

| Action | What it produces |
| --- | --- |
| audio | 48 kHz WAV mix and isolated box and air tracks |
| board | Optional macOS Swift storyboard cut in the board subfolder |
| scene | Editable Blender project with keyed lights and cue markers |
| render | Scene plus dark, green and red Cycles exposures |
| edit | Rebuild audio and cut existing exposures with FFmpeg |
| review | Audio, scene, exposures and H.264 review MP4 |

This first workflow assumes a fixed frame. Each distinct exposure renders once. FFmpeg holds it for the frames specified in the cue sheet. Moving subjects and cameras will require a full image sequence. The Blender scene contains the picture timeline. Sound is assembled separately.

For Resolve, create a 24 fps timeline, import the review MP4 and align voice.wav and air.wav to the start. Mute the MP4 audio when using the isolated tracks. Keep Resolve project exports and original recordings backed up separately.

## Structure

- `studio/` holds shared Python commands and geometry helpers.
- `library/` holds reusable assets and their construction scripts.
- `films/<film>/` holds the story, shots, sound and edit material. Add a JSON shot under shots and point it to a scene builder and a sound builder. Frames start at 1. The scene returns emission sockets by state name. The sound builder writes mix.wav.
- `renders/` holds local output, excluded from Git. Archive selected takes and masters before cleaning this directory.

Run `python3 -m unittest discover -s tests -v` to check timing, audio, provider requests and encoding offline.

## ElevenLabs auditions

The local .env file takes a single ELEVEN_LABS entry. An exported variable takes precedence. Keep the key local. The voices command requests the first page of voices. Speech and music print a dry run unless passed `--generate`, which submits a potentially billable request.

```sh
python3 studio/eleven.py voices
python3 studio/eleven.py speech --voice VOICE_ID
python3 studio/eleven.py music
```

Replace VOICE_ID with a voice from the account. The [opening cue](films/001-haru/sound/opening.json) contains the exact first sentence and an instrumental prompt. Use --cue to select another file in a film's sound folder. Generated MP3s are cached under renders/<film>/auditions by request content. Preserve approved takes separately. Auditions stay out of the mix until selected.

[Speech API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert) · [Music API](https://elevenlabs.io/docs/api-reference/music/compose) · [Voices API](https://elevenlabs.io/docs/api-reference/voices/search)

## Five-camera listening study

Run `python3 studio/run.py review --shot hearing` to rebuild the 48-second study. Run `python3 studio/run.py edit --shot hearing` after changing only the sound or cue timing on existing exposures. The optional Swift board is specific to the original listening test.

In [hearing.json](films/001-haru/shots/hearing.json), each cut begins on its numbered frame. Camera positions and targets use metres. The focus field names a scene object. Each camera and light combination gets one rendered still. A new composition or a previously unused light state needs a fresh review build.

Contrast controls the audience's access to the difference between vowels. Zero gives identical waveforms, one gives full separation. Pitch and total energy stay matched. The reply field controls the lamps independently. After the last cue the air track continues on its own.
