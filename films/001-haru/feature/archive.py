"""Pack either the declared source files or a working copy of the verified edit."""
import argparse
import hashlib
import json
import os
import zipfile

os.environ['HARU_RELEASE']='1'
from edit import FILM, HERE, ROOT, OUT

FEATURE='''
acting aging archive assemble box breeze camera captions card casting close_eye check_edit
check_projects check_touch company crossing_release detail edit exposure eyelids
family grade homestead household inserts lips listeners mix palms plan portrait posture release
review sandals sequencer shoulder square stages timbre touch valley verify verify_lights
village wardrobe weather_sound
'''
PRODUCTION='''
check_haru crossing crossing_motion face finishing haru_asset haru_rig rain
rain_motion world
'''
FACES='children family hands haru-38 haru-79 shizu visitors'


def inventory():
    yield ROOT/'studio/geometry.py'
    yield ROOT/'studio/screening.html'
    yield ROOT/'library/props/lacquer_box.py'
    yield ROOT/'tests/test_release.py'
    yield FILM/'edit/crossing.json'
    yield FILM/'story/original.md'
    yield HERE/'narration.json'
    yield HERE/'shoot.sh'
    for name in FEATURE.split():yield HERE/(name+'.py')
    for name in PRODUCTION.split():yield FILM/'production'/(name+'.py')
    for name in FACES.split():yield FILM/'art/face'/(name+'.png')
    for i in range(21):yield FILM/'sound/performance'/f'{i}.ogg'


def source_files():
    # The guide in the archive covers the release. The original repository
    # separately retains development footage and earlier animation studies.
    guide=(HERE/'README.md').read_text().split('## Previous 540p cut')[0]
    guide=guide.replace('[adult walk](../README.md)','[adult walk](../production/crossing.py)')
    data={'README.md':b'# The Keeping\n\nOpen [the production guide](films/001-haru/feature/README.md) for setup and editing.\n\n'
          b'Run the following from this directory with Blender 5.3, Python 3, FFmpeg and ffprobe installed.\n\n'
          b'```sh\npython3 films/001-haru/feature/release.py\n```\n\n'
          b'The movie, editable scenes and screening page will appear in `renders/001-haru/release/`.\n',
          'films/001-haru/feature/README.md':guide.encode()}
    for source in inventory():
        name=source.relative_to(ROOT).as_posix()
        if source.is_symlink() or not source.resolve().is_relative_to(ROOT.resolve()):
            raise ValueError('Unexpected source path '+name)
        data[name]=source.read_bytes()
    return data


def digest(file):
    if isinstance(file,bytes):
        return hashlib.sha256(file).hexdigest()
    h=hashlib.sha256()
    with file.open('rb') as src:
        for block in iter(lambda:src.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def project_files():
    """The inputs to an editable film, including each self-contained 3D shot."""
    from plan import takes
    from release import STEMS
    yield OUT/'The-Keeping.blend'
    yield OUT/'English.srt'
    for name in STEMS:
        yield OUT/'stems'/(name+'.wav')
    for key in takes:
        if (OUT/key/'replacement.pending').exists():
            raise RuntimeError('Incomplete replacement of '+key)
        yield OUT/key/'scene.blend'
        yield OUT/'cut'/(key+'.mp4')


def media():
    yield from project_files()
    from assemble import reviews
    for name in reviews:
        yield OUT/(name+'.mp4')
        yield OUT/(name+'.srt')
    for name in ('The-Keeping.mp4','Review.html','shots.csv','preview/editor.png',
                 'chapters.txt','verification.json'):
        yield OUT/name


def working_files():
    report=json.loads((OUT/'verification.json').read_text())
    if digest(OUT/'The-Keeping.mp4')!=report['sha256']:
        raise RuntimeError('The film has changed since verification')
    checked={file.relative_to(OUT).as_posix():digest(file) for file in project_files()}
    if report['project_files']!=checked:
        raise RuntimeError('The edit or its inputs have changed since verification')
    files=source_files()
    files['README.md']=b"""# The Keeping

[Play the film](renders/001-haru/release/The-Keeping.mp4) | [Review shots](renders/001-haru/release/Review.html) | [Open the edit](renders/001-haru/release/The-Keeping.blend) | [Production guide](films/001-haru/feature/README.md)

Extract the entire folder before opening Blender 5.3. The cut and sound files use relative paths. Keep them with the project. Each shot has a packed scene in its own folder beside the edit.

To change one performance, make a backup, edit and save that camera's scene.blend, then run these commands from this directory. Here the shot is guess.

```sh
python3 films/001-haru/feature/release.py --only guess --saved --replace
python3 films/001-haru/feature/release.py --from-cuts
```

The second command rebuilds the generated timeline and film from all 63 graded clips. Save a hand-edited timeline separately. To export a manual recut use Blender directly. The package omits the raw PNG sequences. Running release.py with no arguments will generate them again.
"""
    for file in media():
        if file.is_symlink() or not file.resolve().is_relative_to(OUT.resolve()) or not file.is_file():
            raise ValueError('Invalid project file '+str(file))
        files[file.relative_to(ROOT).as_posix()]=file
    return files


def publish(project=False):
    data=working_files() if project else source_files()
    manifest=''.join(f'{digest(data[name])}  {name}\n' for name in sorted(data))
    data['SHA256SUMS']=manifest.encode()
    OUT.mkdir(parents=True,exist_ok=True)
    variant='project' if project else 'source'
    root='The-Keeping-project/' if project else 'The-Keeping/'
    target=OUT/f'The-Keeping-{variant}.zip'
    tmp=target.with_suffix('.part.zip')
    with zipfile.ZipFile(tmp,'w') as archive:
        for name,value in sorted(data.items()):
            item=zipfile.ZipInfo(root+name)
            item.external_attr=(0o100755 if name.endswith('.sh') else 0o100644)<<16
            packed=name.endswith(('.png','.ogg','.mp4','.blend'))
            method=zipfile.ZIP_STORED if packed else zipfile.ZIP_DEFLATED
            if isinstance(value,bytes):
                archive.writestr(item,value,compress_type=method)
            else:
                archive.write(value,root+name,compress_type=method,compresslevel=2)
    with zipfile.ZipFile(tmp) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist())==len(data)
    print(tmp.replace(target),len(data),'files',flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--project',action='store_true',help='Include the verified film, timeline, cameras and graded media')
    publish(cli.parse_args().project)
