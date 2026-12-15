from pathlib import Path
import runpy
import unittest

film = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'films/001-haru/cut/timeline.py'))
shots = film['SHOTS']
keys = film['BY_KEY']


class FilmTest(unittest.TestCase):
    def test_continuity(self):
        frame = 0
        for shot in shots:
            self.assertEqual(shot['start'], frame)
            self.assertGreater(shot['end'], frame)
            frame = shot['end']
        self.assertEqual(frame, 9828)
        self.assertEqual(len(keys), len(shots))

    def test_hearing(self):
        before, after = [], []
        for shot in shots:
            lit = shot['start'] < keys['summer']['start']
            for time, word, contrast in shot['words']:
                self.assertLess(shot['start'], keys['stopped']['start'])
                self.assertEqual(shot['source'] in film['STATES'], lit)
                self.assertLessEqual(time * film['FPS'] + 30, shot['end'] - shot['start'])
                (before if lit else after).append(contrast)
        self.assertEqual(before, sorted(before))
        self.assertEqual(after, sorted(after, reverse=True))
        self.assertEqual((before[0], before[-1], after[0]), (0, 1, 1))
        self.assertLess(after[-1], .05)

    def test_panels(self):
        for shot in shots:
            src = shot['source']
            if src[-1].isdigit():
                self.assertIn(src[-1], '1234')
                art = film['FILM'] / 'art'
                folder = art if src.startswith('realism') else art / 'film'
                self.assertTrue((folder / (src[:-1] + '.png')).is_file(), src)
