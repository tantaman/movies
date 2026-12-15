import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from studio.run import ROOT, edit, timeline


class ListeningTest(unittest.TestCase):
    def setUp(self):
        self.shot = json.loads((ROOT/'films/001-haru/shots/listening.json').read_text())

    def test_replies(self):
        states = timeline(self.shot)
        self.assertEqual(len(states), 384)
        self.assertEqual(states[38:51], ['dark']+['green']*11+['dark'])
        self.assertEqual(states[110:123], ['dark']+['red']*11+['dark'])
        self.assertEqual(set(states[123:]), {'dark'})

    def test_overlap(self):
        self.shot['cues'][1]['frame'] = 25
        with self.assertRaises(ValueError):
            timeline(self.shot)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'needs FFmpeg')
    def test_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for state, color in zip(self.shot['states'], ['black','lime','red']):
                subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',f'color={color}:s=32x32',
                                '-frames:v','1',str(folder/(state+'.png'))], check=True)
            import runpy
            import wave
            runpy.run_path(str(ROOT/'films/001-haru/sound/box.py'))['build'](self.shot, folder)
            with wave.open(str(folder/'voice.wav')) as wav:
                self.assertEqual(wav.getframerate(),48000)
                self.assertEqual(wav.getnframes(),16*48000)
                words = []
                for cue in self.shot['cues']:
                    wav.setpos((cue['frame']-1)*2000)
                    words.append(wav.readframes(48000))
                self.assertNotEqual(words[0],words[1])
                self.assertEqual(words[:2],words[2:])
            edit(self.shot, folder)
            result = subprocess.check_output(['ffprobe','-v','error','-show_streams',
                                              '-of','json',str(folder/'review.mp4')])
            video, audio = json.loads(result)['streams']
            self.assertEqual(video['nb_frames'],'384')
            self.assertEqual(audio['sample_rate'],'48000')
            self.assertEqual(float(audio['duration']),16)


class AuditionsTest(unittest.TestCase):
    def test_offline_and_cache(self):
        from unittest.mock import patch
        from studio import eleven
        cue = ROOT/'films/001-haru/sound/opening.json'
        with tempfile.TemporaryDirectory() as tmp, patch.object(eleven,'ROOT',Path(tmp)), \
                patch.object(eleven,'request',return_value=b'audio') as request, patch('builtins.print'):
            for kind in ('speech','music'):
                eleven.audition(kind, cue, 'test_voice', False)
            request.assert_not_called()
            for kind in ('speech','music'):
                for _ in range(2):
                    eleven.audition(kind, cue, 'test_voice', True)
            self.assertEqual(request.call_count,2)
            speech, music = request.call_args_list
            self.assertIn('/text-to-speech/test_voice?', speech.args[0])
            self.assertIn('/v1/music?', music.args[0])
            self.assertTrue(json.loads(music.args[1])['force_instrumental'])


class HearingTest(unittest.TestCase):
    def test_cuts_and_blackout(self):
        from studio.run import exposures
        shot = json.loads((ROOT/'films/001-haru/shots/hearing.json').read_text())
        plates = exposures(shot)
        self.assertEqual(len(plates), 48*24)
        self.assertEqual(len(set(plates)), 11)
        self.assertEqual(plates[52:54], ['child-dark','child-green'])
        self.assertEqual(plates[414], 'certain-dark')
        self.assertEqual(set(plates[670:]), {'waiting-dark', 'after-dark'})
        shot['cuts'][1]['frame'] = 1
        with self.assertRaises(ValueError):
            exposures(shot)

    def test_vowels(self):
        import runpy
        perceived = runpy.run_path(str(ROOT/'films/001-haru/sound/box.py'))['perceived']
        self.assertEqual(perceived('a', 0), perceived('b', 0))
        distance = []
        for contrast in (.04, .5, 1):
            a, b = (perceived(word, contrast) for word in 'ab')
            self.assertAlmostEqual(sum(x*x for x in a), sum(x*x for x in b))
            distance.append(sum((x-y)**2 for x,y in zip(a,b)))
        self.assertGreater(distance[2], distance[1])
        self.assertGreater(distance[1], distance[0])
