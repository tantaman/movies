"""Optional ElevenLabs auditions. No network access on dry runs."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def key():
    value = os.getenv('ELEVEN_LABS')
    if not value and (ROOT/'.env').is_file():
        for line in (ROOT/'.env').read_text().splitlines():
            name, _, entry = line.partition('=')
            if name.strip() == 'ELEVEN_LABS':
                value = entry.strip().strip('"').strip("'")
                break
    if not value:
        raise SystemExit('Set ELEVEN_LABS in .env or the environment')
    return value


def request(path, body=None):
    req = Request('https://api.elevenlabs.io'+path, data=body,
                  headers={'xi-api-key': key(), 'Content-Type':'application/json'})
    try:
        with urlopen(req, timeout=180) as response:
            if body and not response.headers.get_content_type().startswith('audio/'):
                raise SystemExit('Expected audio from ElevenLabs')
            return response.read()
    except HTTPError as error:
        raise SystemExit(f'ElevenLabs HTTP {error.code}') from None
    except (URLError, TimeoutError):
        raise SystemExit('Cannot reach ElevenLabs. Check network access.') from None


def audition(kind, cue, voice, generate):
    if kind == 'speech' and not re.fullmatch('[a-zA-Z0-9_-]+', voice):
        raise SystemExit('Pass --voice with a voice ID from the voices command')
    path = '/v1/music' if kind == 'music' else '/v1/text-to-speech/'+voice
    path += '?output_format=mp3_44100_128'
    payload = json.loads(cue.read_text())[kind]
    body = json.dumps(payload, sort_keys=True).encode()
    digest = sha256(path.encode()+body).hexdigest()[:16]
    dest = ROOT/'renders'/cue.parent.parent.name/'auditions'/f'{kind}-{digest}.mp3'
    if dest.exists():
        print('Cached', dest)
    elif not generate:
        print('Dry run', path, payload)
    else:
        audio = request(path, body)
        if not audio:
            raise SystemExit('Empty response')
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(audio)
        print(dest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('kind', choices=['voices','speech','music'])
    parser.add_argument('--cue', type=Path, default=ROOT/'films/001-haru/sound/opening.json')
    parser.add_argument('--voice', default='')
    parser.add_argument('--generate', action='store_true', help='Submit a billable generation')
    args = parser.parse_args()
    if args.kind == 'voices':
        for voice in json.loads(request('/v2/voices?page_size=100'))['voices']:
            print(voice['voice_id'], voice['name'])
    else:
        audition(args.kind, args.cue, args.voice, args.generate)
