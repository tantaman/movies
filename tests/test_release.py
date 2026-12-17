"""Edit, accessibility, recovery and media tests for the full-rate cut."""
import importlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
FEATURE=ROOT/'films/001-haru/feature'


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=['edit','plan','grade','assemble','release','captions','review','archive']
        original={k:sys.modules.pop(k,None) for k in names}
        sys.path.insert(0,str(FEATURE))
        try:
            with patch.dict(os.environ,{'HARU_RELEASE':'1'}):
                for name in names:
                    setattr(cls,name,importlib.import_module(name))
        finally:
            sys.path.remove(str(FEATURE))
            for key,module in original.items():
                if module:sys.modules[key]=module
                else:sys.modules.pop(key,None)

    def test_schedule(self):
        self.assertEqual(self.edit.OUT,ROOT/'renders/001-haru/release')
        self.assertEqual(self.edit.SIZE,(1920,1080))
        self.assertEqual(len(self.plan.takes),63)
        cursor=0
        for key,cut in self.plan.segments.items():
            self.assertEqual(cursor,cut['start'])
            self.assertEqual(len(list(self.assemble.frames(key))),cut['frames'])
            self.assertEqual(self.plan.lookup(key)[0],cut['kind'])
            self.assertTrue((FEATURE/(cut['kind']+'.py')).is_file())
            self.assertGreater(cut['frames'],0)
            cursor+=cut['frames']
        self.assertEqual(cursor,9312)
        self.assertCountEqual(self.release.PRIORITY,self.plan.takes)

    def test_match_cuts(self):
        for name,expected in [('crossing',[('walk',108),('approach',72),('reaction',108)]),
                              ('road',[('sister',54),('road',90)]),('plum',[('plum',60),('giving',60)])]:
            cuts=[(k,c['frames']) for k,c in self.plan.segments.items() if c['beat']==name]
            self.assertEqual(cuts,expected)
        reply=self.edit.words[9][0]+self.edit.ANSWER_DELAY
        camera=self.plan.segments['approach']
        self.assertLessEqual(camera['start'],reply*24)
        self.assertLess(reply*24,camera['start']+camera['frames'])

    def test_screening_index(self):
        rows=self.review.index()
        self.assertEqual([c['shot'] for c in rows],list(self.plan.takes))
        self.assertEqual(list(dict.fromkeys(c['chapter'] for c in rows)),
                         list(self.assemble.chapters.values()))
        for item in rows:
            self.assertIn(item['preview'],range(item['start'],item['start']+item['frames']))
            self.assertEqual(item['project'],item['shot']+'/scene.blend')
        self.assertEqual(self.review.timecode(rows[-1]['start']+rows[-1]['frames']),'00:06:28:00')
        self.assertEqual(self.review.timecode(rows[14]['start']+rows[14]['frames']),'00:01:27:06')

    def test_learning_and_loss(self):
        before=[c for t,_,c in self.edit.words if t<self.edit.shots['crossing']['start']]
        after=[c for t,_,c in self.edit.words if t>=self.edit.shots['crossing']['start']]
        self.assertEqual(before,sorted(before))
        self.assertEqual(after,sorted(after,reverse=True))
        self.assertEqual(len(before),9)
        self.assertEqual(len(after),6)
        for index in (0,1,6,7,8,14):
            _,word,level=self.edit.words[index]
            caption=self.captions.word_caption(level,word)
            pair=self.captions.word_caption(level,'b' if word=='a' else 'a')
            self.assertEqual(caption==pair,index in (0,1,14))
            self.assertNotRegex(caption.lower(),'red|green')

    def test_caption_trim(self):
        cues=('1\n00:00:02,200 --> 00:00:03,900\nstart\n\n'
              '2\n00:00:04,000 --> 00:00:05,000\nother\nline\n\n'
              '3\n00:00:05,100 --> 00:00:06,000\ntail\n')
        self.assertEqual(self.assemble.window(cues,3100,5300),
                         '1\n00:00:00,000 --> 00:00:00,800\nstart\n\n'
                         '2\n00:00:00,900 --> 00:00:01,900\nother\nline\n')
        self.assertEqual(self.assemble.reviews['Prediction'],(54,78))
        self.assertEqual(self.assemble.include(*self.assemble.reviews['Prediction']),
                         'ears lesson guess red plum giving'.split())
        self.assertEqual(self.assemble.include(*self.assemble.reviews['Crossing']),
                         'rain walk approach reaction lane broom test'.split())

    def test_partial_frame_recovery(self):
        header=b'\x89PNG\r\n\x1a\n'+struct.pack('>I4sII',13,b'IHDR',1920,1080)
        end=b'\0\0\0\0IEND\xaeB`\x82'
        with tempfile.TemporaryDirectory() as folder:
            frame=Path(folder)/'f0001.png'
            self.assertFalse(self.assemble.complete_frame(frame,self.edit.SIZE))
            frame.write_bytes(header)
            self.assertFalse(self.assemble.complete_frame(frame,self.edit.SIZE))
            with patch.object(self.release,'frames',lambda k:[frame]):
                self.release.repair('gift')
            self.assertFalse(frame.exists())
            self.assertEqual(next(Path(folder).glob('*.incomplete')).read_bytes(),header)
            frame.write_bytes(header+end)
            self.assertFalse(self.assemble.complete_frame(frame,(960,540)))
            self.assertTrue(self.assemble.complete_frame(frame,self.edit.SIZE))

    def test_optional_captions_only_changes_one_flag(self):
        def box(kind,data):
            return struct.pack('>I4s',len(data)+8,kind)+data
        def track(idx,flag):
            header=struct.pack('>IIIIII',flag,0,0,idx,0,0)
            return box(b'trak',box(b'tkhd',header))
        def movie(flag):
            return box(b'moov',track(1,3)+track(2,3)+track(3,flag))+box(b'mdat',b'encoded frames')
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'switchable.mp4'
            path.write_bytes(movie(3))
            subtitle=dict(codec_name='mov_text',id='0x3',disposition={'default':1})
            with patch.object(self.assemble,'inspect',lambda p:{'streams':[subtitle]}):
                self.assemble.optional_captions(path)
            self.assertEqual(path.read_bytes(),movie(2))

    def test_retake_recovers_manual_camera(self):
        driver=self.release
        with tempfile.TemporaryDirectory() as folder, patch.object(driver,'OUT',Path(folder)):
            scene=Path(folder)/'guess'/'scene.blend'
            scene.parent.mkdir()
            scene.touch()
            with patch.object(driver,'repair'),patch.object(driver,'run',side_effect=RuntimeError):
                with self.assertRaises(RuntimeError):
                    driver.render('guess',replace=True,saved=True)
            self.assertEqual(driver.retake('guess').read_text(),'saved')
            with patch.object(driver,'repair'),patch.object(driver,'run') as run, \
                 patch.object(driver,'ready',return_value=True),patch.object(driver,'compile_shot') as encode:
                driver.render('guess')
                self.assertIn(scene,run.call_args.args)
                self.assertIn('use_overwrite=True',' '.join(map(str,run.call_args.args)))
                encode.assert_called_once_with('guess')
            self.assertFalse(driver.retake('guess').exists())

    def test_local_performances(self):
        for index in range(21):
            with (self.edit.AUDIO/f'{index}.ogg').open('rb') as f:
                self.assertEqual(f.read(4),b'OggS')
        for role in ('children','shizu','haru-38','haru-79','hands','visitors','family'):
            self.assertTrue(self.assemble.complete_frame(FEATURE.parent/'art/face'/(role+'.png')))

    def test_graded_edit_without_raw_frames(self):
        film=self.assemble
        video=dict(width=1920,height=1080,avg_frame_rate='24/1',nb_frames='144',
                   codec_name='h264',pix_fmt='yuv420p',color_space='bt709',
                   color_primaries='bt709',color_transfer='bt709',color_range='tv')
        with tempfile.TemporaryDirectory() as folder,patch.object(film,'parts',Path(folder)), \
             patch.object(film,'OUT',Path(folder)),patch.object(film,'inspect',return_value={'streams':[video]}):
            (Path(folder)/'guess.mp4').touch()
            self.assertTrue(film.current('guess',from_cuts=True))
            self.assertFalse(film.current('guess'))
            video['color_transfer']='iec61966-2-1'
            self.assertFalse(film.current('guess',from_cuts=True))
            video['color_transfer']='bt709'
            video['nb_frames']='143'
            self.assertFalse(film.current('guess',from_cuts=True))

    def test_grade_is_applied_in_rgb(self):
        grade=self.grade
        self.assertFalse(set(grade.looks)-set(self.plan.takes))
        for name,(points,shift) in grade.curves.items():
            self.assertEqual(len(points),len(grade.levels),name)
            self.assertEqual(sorted(points),list(points),name)
            self.assertTrue(0<=points[0]-shift and points[-1]+shift<=1)
        self.assertNotEqual(grade.filters('guess'),grade.filters('walk'))
        for key in self.plan.takes:
            card=self.plan.segments[key]['kind']=='card'
            filters=grade.filters(key,card)
            self.assertEqual(filters[0],'format=rgb24')
            self.assertEqual(any(f.startswith('curves=') for f in filters),not card)
            self.assertIn('out_range=tv',filters[-3])
            self.assertEqual(filters[-2],'format=yuv420p')
            self.assertIn('color_trc=bt709',filters[-1])

    def test_portable_edit_contents_and_changed_camera(self):
        bundle=self.archive
        modules={'plan':self.plan,'release':self.release,'assemble':self.assemble}
        with tempfile.TemporaryDirectory() as folder,patch.dict(sys.modules,modules), \
             patch.object(bundle,'ROOT',Path(folder)),patch.object(bundle,'OUT',Path(folder)/'release'), \
             patch.object(bundle,'source_files',return_value={}):
            for path in bundle.media():
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(path.name.encode())
            files={p.relative_to(bundle.OUT).as_posix():bundle.digest(p) for p in bundle.project_files()}
            report={'sha256':bundle.digest(bundle.OUT/'The-Keeping.mp4'),'project_files':files}
            (bundle.OUT/'verification.json').write_text(json.dumps(report))
            (bundle.OUT/'guess/f0001.png').touch()
            (bundle.OUT/'.env').touch()
            bundle.publish(project=True)
            with zipfile.ZipFile(bundle.OUT/'The-Keeping-project.zip') as package:
                names=package.namelist()
                self.assertEqual(sum(name.endswith('/scene.blend') for name in names),63)
                self.assertEqual(sum('/cut/' in name for name in names),63)
                self.assertEqual(sum('/stems/' in name for name in names),6)
                self.assertFalse(any(name.endswith(('.env','f0001.png')) for name in names))
            (bundle.OUT/'guess/scene.blend').write_bytes(b'new take')
            with self.assertRaisesRegex(RuntimeError,'inputs have changed'):
                bundle.working_files()

    def test_release_if_rendered(self):
        path=self.edit.OUT/'The-Keeping.mp4'
        if not path.exists():self.skipTest('requires rendered master')
        info=self.assemble.inspect(path)
        video,audio,text=info['streams'][:3]
        self.assertEqual((video['width'],video['height']),self.edit.SIZE)
        self.assertTrue(self.grade.delivery_format(video))
        self.assertEqual(video['nb_frames'],'9312')
        self.assertEqual(video['avg_frame_rate'],'24/1')
        self.assertEqual(float(video['duration']),388)
        self.assertEqual(float(audio['duration']),388)
        self.assertEqual(audio['sample_rate'],'48000')
        self.assertEqual(text['codec_name'],'mov_text')
        self.assertEqual(text['disposition']['default'],0)
        self.assertEqual(len(info['chapters']),9)
