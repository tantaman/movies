"""Index the published cut for local, frame-specific screening notes."""
import base64
import csv
import html
import json
import os
import re
import subprocess

os.environ['HARU_RELEASE']='1'
from edit import OUT, ROOT, FPS, clock
from assemble import timeline, chapters, ms

# Choose a legible pose inside each shot. Time references use the first frame.
TITLES={
    'title':'The Keeping','mountains':'Across the paddies','monk':'The lacquered chest',
    'council':'The elders','gift':'The first two replies','winter':'The first winter',
    'porch':'In his mother’s arms','ears':'Haru listens','lesson':'Two words',
    'guess':'The prediction','red':'The answer','plum':'His grandfather',
    'giving':'A plum','dirt':'Two marks and a horse','sister':'His sister',
    'road':'At eleven','paddy':'Working the rice','marriage':'Shizu',
    'knowing':'Without looking','arrival':'The traveler','scholar':'A matter of chance',
    'crowd':'In the square','argument':'A reply','pass':'The scholar’s glance',
    'nod':'Haru nods','ridge':'The missing mountain','rain':'Summer rain',
    'walk':'Crossing at dusk','approach':'The first missing light','reaction':'A second look',
    'lane':'The way home','broom':'Sweeping','test':'No answer','naming':'The red sound',
    'book':'The empty page','empty':'The square in winter','awake':'Before dawn',
    'frost':'Snow on the lid','doubt':'The last distinction','water':'Two stones',
    'sweep':'Back to the broom','decision':'He keeps listening','fruit':'A memory',
    'child':'Another child','memory':'The offered plum','son':'His son','hear':'A father listens',
    'together':'Inheritance','last':'The last word','stopped':'The morning after',
    'old':'Haru returns','hand':'His hand on the lid','shadow':'The moving shadow',
    'faith':'The keeping','wind':'The plum trees','home':'That old thing',
    'hands':'She takes his hand','veranda':'The veranda','clouds':'The weather of the world',
    'eyes':'He opens his eyes','tea':'Tea for two','credits':'Credits','black':'End'
}
POSES={'gift':78,'lesson':97,'guess':115,'red':31,'plum':36,'giving':58,'dirt':154,'sister':39,
       'marriage':36,'knowing':79,'argument':79,'nod':38,'walk':53,'approach':42,
       'reaction':86,'memory':142,'son':125,'together':183,'old':152,'hand':108,'hands':108,
       'eyes':101,'tea':120}


def timecode(frame):
    seconds,sub=divmod(frame,FPS)
    return f'{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02}:{sub:02}'


def index():
    rows=[]
    chapter=None
    assert list(TITLES)==list(timeline)
    for key,c in timeline.items():
        chapter=chapters.get(key,chapter)
        first=c['start']
        length=c['frames']
        local=POSES.get(key,length//2)
        assert 0<local<=length
        rows.append(dict(shot=key,title=TITLES[key],chapter=chapter,
                         start=first,frames=length,preview=first+local-1,
                         project=key+'/scene.blend'))
    return rows


def still(movie,frame,width=256):
    jpeg=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','2',
        '-ss',f'{frame*1000000//FPS}us','-i',movie,'-frames:v','1','-vf',f'scale={width}:-2:flags=lanczos',
        '-threads','1','-q:v','3','-an','-sn','-c:v','mjpeg','-f','image2pipe','-'])
    if not jpeg.startswith(b'\xff\xd8') or not jpeg.endswith(b'\xff\xd9'):
        raise ValueError(f'Could not decode preview frame {frame+1}')
    return 'data:image/jpeg;base64,'+base64.b64encode(jpeg).decode('ascii')


def publish(folder=OUT,source=None):
    source=source or folder/'The-Keeping.mp4'
    title='The Keeping'
    rows=index()
    for item in rows:item['image']=still(source,item['preview'])
    poster=still(source,rows[1]['preview'],1280)
    cues=[]
    for block in (folder/'English.srt').read_text().strip().split('\n\n'):
        _,t,*words=block.splitlines()
        a,b=[ms(x) for x in t.split(' --> ')]
        cues.append([a/1000,b/1000,'\n'.join(words)])
    film=dict(title=title,movie=source.name,poster=poster,frames=clock*FPS,
              fps=FPS,cuts=rows,captions=cues)
    data=json.dumps(film,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    template=(ROOT/'studio/screening.html').read_text()
    screen=template.replace('@@TITLE@@',html.escape(title)).replace('@@FILM@@',data)
    assert json.loads(re.search(r'<script id="data" type="application/json">(.+?)</script>',screen)[1])==film
    path=folder/'Review.html'
    temp=path.with_suffix('.part.html')
    temp.write_text(screen)
    temp.replace(path)
    with (folder/'shots.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['Shot','Name','Chapter','Timecode in','Timecode out (exclusive)',
                         'Blender edit in','Blender edit out (inclusive)','Frames','Project'])
        for item in rows:
            start=item['start']
            stop=start+item['frames']
            writer.writerow([item['shot'],item['title'],item['chapter'],timecode(start),
                             timecode(stop),start+1,stop,item['frames'],item['project']])
    print(path,len(rows),'shots',len(cues),'captions',flush=True)


if __name__=='__main__':publish()
