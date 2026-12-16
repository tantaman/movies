import json
import math
import runpy
import unittest

from studio.run import ROOT, timeline

film = ROOT/'films/001-haru'
script = json.loads((film/'edit/crossing.json').read_text())
motion = runpy.run_path(str(film/'production/crossing_motion.py'))


class CrossingTest(unittest.TestCase):
    def test_camera_clock(self):
        frame = 1
        paths = set()
        for shot in script['shots']:
            self.assertEqual(shot['start'], frame)
            for i in range(1, shot['count'] + 1):
                paths.add(shot['path'] % i)
            frame += shot['count']
        self.assertEqual(frame - 1, script['frames'])
        self.assertEqual(len(paths), script['frames'])
        self.assertEqual(script['frames'], 12 * script['fps'])

    def test_no_replies(self):
        self.assertEqual(set(timeline(script)), {'dark'})
        for shot, cue in zip(script['shots'], script['cues']):
            self.assertGreaterEqual(cue['frame'], shot['start'])
            expected = cue['frame'] + script['delay']
            self.assertLess(expected, shot['start'] + shot['count'])

    def test_support_foot(self):
        # Check an actual point on the sole, since the ankle moves during the roll.
        contacts = script['steps']
        for i, (a, b) in enumerate(zip(contacts, contacts[1:])):
            side = 1 if i % 2 == 0 else -1
            for f in range(a, b + 1):
                t = motion['phase'](f, contacts)
                (x, y, z), pitch, yaw = motion['foot'](side, t)
                p, r = math.radians(pitch), math.radians(yaw)
                pivot = motion['TOE' if p > 0 else 'HEEL']
                sole = motion['SOLE']
                self.assertAlmostEqual(z + pivot*math.sin(p) - sole*math.cos(p), 0)
                delta = pivot*(math.cos(p)-1) + sole*math.sin(p)
                self.assertAlmostEqual(y + delta*math.cos(r), motion['plants'][i+1])
                if f == a:
                    planted = x - delta*math.sin(r)
                self.assertAlmostEqual(x - delta*math.sin(r), planted)

    def test_reach_and_clearance(self):
        for f in range(1, 109):
            t = motion['phase'](f, script['steps'])
            _, _, sockets = motion['pelvis'](t)
            for side in (-1, 1):
                ankle, pitch, _ = motion['foot'](side, t)
                self.assertLess(math.dist(sockets[side], ankle), 2*motion['LEG'])
                p = math.radians(pitch)
                for end in ('TOE', 'HEEL'):
                    height = ankle[2]+motion[end]*math.sin(p)-motion['SOLE']*math.cos(p)
                    self.assertGreaterEqual(height, -1e-8)
                if f >= script['steps'][-1]+4:
                    self.assertAlmostEqual(pitch, 0)
                    self.assertAlmostEqual(ankle[2], motion['SOLE'])

    def test_final_step(self):
        contacts = script['steps']
        self.assertEqual(len(contacts), len(motion['plants'])-1)
        for f in range(contacts[-1]+1, 109):
            t = motion['phase'](f, contacts)
            for side in (-1, 1):
                self.assertAlmostEqual(motion['stride'](side, t)[1], 0)
