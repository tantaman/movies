from pathlib import Path
import runpy
import unittest
import wave
import json

root=Path(__file__).resolve().parents[1]
feature=root/'films/001-haru/feature'
film=runpy.run_path(str(feature/'edit.py'))
shots=film['shots']
out=film['OUT']

class Feature(unittest.TestCase):
    def test_cut(self):
        cursor=0
        for name,s in shots.items():
            self.assertEqual(s['start'],cursor)
            self.assertIn(s['kind'],['box','set','portrait','crossing','card'])
            self.assertEqual(int(s['d']*12),s['d']*12)
            cursor+=s['d']
        self.assertEqual(cursor,388)
        self.assertEqual(len(shots),59)

    def test_narration_windows(self):
        for i,line in enumerate(film['LINES']):
            start=film['voices'][i]
            end=start+line['seconds']
            windows=[(start,end)]
            if i==2:
                cut=start+film['PREDICTION_BREAK']
                end+=film['QUOTE_START']-cut
                windows=[(start,cut),(film['QUOTE_START'],end)]
            self.assertLess(end,film['voices'].get(i+1,film['clock']))
            for t,w,c in film['words']:
                for a,b in windows:
                    self.assertTrue(t+.72<=a or b<=t,(i,t))
        for i in range(21):
            with (film['AUDIO']/f'{i}.ogg').open('rb') as f:
                self.assertEqual(f.read(4),b'OggS')

    def test_prediction(self):
        offset,word,_=shots['red']['calls'][0]
        self.assertEqual(word,'b')
        call=shots['red']['start']+offset
        quote=film['QUOTE_START']
        end=quote+film['LINES'][2]['seconds']-film['PREDICTION_BREAK']
        self.assertGreaterEqual(quote,call+.72)
        self.assertGreaterEqual(call+film['ANSWER_DELAY'],end+.4)
        times=[t for t,_,_ in film['words']]
        for first,second in zip(times,times[1:]):
            self.assertGreaterEqual(second-first,film['ANSWER_DELAY']+.5)

    def test_cues(self):
        before=[]
        after=[]
        for s in shots.values():
            if s['kind']!='box': continue
            self.assertEqual(s['light'],s['start']<shots['crossing']['start'])
            for t,w,c in s['calls']:
                self.assertIn(w,['a','b'])
                if s['light']:
                    answer=t+film['ANSWER_DELAY']
                    self.assertGreaterEqual(answer,0)
                    self.assertGreaterEqual(s['d'],answer+.5)
                self.assertEqual(int(t*12),t*12)
                (before if s['light'] else after).append(c)
        self.assertEqual(before,sorted(before))
        self.assertEqual(after,sorted(after,reverse=True))
        self.assertEqual((before[0],before[-1]),(0,1))
        self.assertLess(after[-1],.05)

    @unittest.skipUnless((out/'stems/box.wav').is_file(),'requires feature renders')
    def test_last_word(self):
        with wave.open(str(out/'stems/box.wav')) as track:
            rate=track.getframerate()
            self.assertEqual(track.getnframes(),388*rate)
            track.setpos(shots['stopped']['start']*rate)
            self.assertFalse(any(track.readframes(90*rate)))
