"""The Keeping. All offsets are seconds on a 24 fps timeline. Panels count from one."""
from pathlib import Path

FILM=Path(__file__).resolve().parents[1]
ROOT=FILM.parents[1]
OUT=ROOT/'renders'/FILM.name/'master'
FPS=24
SHOTS=[]
def cut(key,seconds,source,text='',*,words=(),weather='',fade='',card=''):
    assert seconds*FPS==int(seconds*FPS)
    start=SHOTS[-1]['end'] if SHOTS else 0
    SHOTS.append(dict(key=key,source=source,text=text,start=start,end=start+int(seconds*FPS),
                      words=words,weather=weather,fade=fade,card=card))

# I. A year before Haru.
cut('title',6,'black','The Keeping',card='title')
cut('path',7,'arrival1','The box came to the village\nthe year before Haru was born.',fade='in',weather='air')
cut('knot',4,'arrival2')
cut('gift',6,'arrival3','“It is a gift,” the monk said.\n“No one owes it anything.”')
cut('elders',8,'arrival4','The elders could not decide whose house deserved it,\nor whose house deserved to be free of it.')
cut('first',8,'gift',words=((1,'a',0),(4.75,'b',0)))
cut('snow',6,'childhood1','A winter passed.',weather='snow')
cut('sandals',6,'childhood2','A summer. Another winter.',weather='air')
cut('porch',7,'childhood3','Haru was born in the house nearest the square.')
cut('weather',7,'realism1','He learned its voice as weather,\nas the grammar of a place.',weather='air')
# II. A private language.
cut('ear',5,'realism2','At four, he heard two words.')
cut('listen',9,'child',words=((.5,'b',.21),(3.25,'a',.37),(6.5,'a',.48)))
cut('prediction',5,'childhood4','“The next one will be red.”')
cut('answer',3,'child',words=((.25,'b',.57),))
cut('plum',6,'childhood4','His grandfather called it a lucky feeling\nand gave him a plum.')
cut('drawing',7,'growing1','At seven he drew the two sounds in the dirt.\nHis sister drew a horse.')
cut('father',6,'growing2','“That one, Father. That one.”')
cut('beetle',5,'gift','“Yes,” his father said. “The box does that.”',words=((.5,'a',.69),))
cut('eleven',7,'growing3','By eleven he had stopped trying to explain.',fade='out',weather='air')
# III. A public witness.
cut('paddy',7,'growing4','He worked the rice.',fade='in',weather='air')
cut('shizu',7,'scholar1','He married Shizu. She sang in the evenings.')
cut('knowledge',9,'child','He knew the answer as he knew his own left hand.',words=((.5,'b',.9),(3.5,'a',1),(6.5,'b',1)))
cut('arrival',7,'scholar2','When Haru was thirty, a traveling scholar\ncame to see the box.')
cut('lecture',7,'scholar3','“The sounds are identical.\nThe lights come on by chance.”')
cut('certainty',8,'proof',words=((.75,'a',1),(3.25,'a',1),(6,'b',1)))
cut('explanation',6,'scholar3','“The mind wants to find a pattern.\nThat is the oldest trouble of the mind.”')
cut('nod',6,'scholar4','Haru nodded. It was cheaper than speaking.')
cut('reply',4,'proof',words=((.75,'a',1),))
cut('map',8,'black','The scholar was wrong in the way a map is wrong\nthat has left off a mountain.',card='thought')
# IV. Nobody sees the failure happen.
cut('summer',5,'wide','In the summer of his thirty-eighth year,\nthe box changed.',weather='rain',fade='in')
cut('stop',3.5,'look',words=((.375,'b',1),))
cut('approach',3,'move')
cut('look',4,'haru')
cut('dark',6,'box',words=((.5,'a',1),(3.75,'b',1)))
cut('alone',7,'wide','Nothing the village knew how to read had changed.',weather='rain',fade='out')
cut('sweep',6,'winter1','He began to conduct small private experiments.',fade='in')
cut('test',5,'winter2','That was the red sound.',words=((.375,'b',.73),))
cut('nothing',5,'reverse',words=((1.25,'a',.53),))
cut('winter',8,'winter3','What if the boy had simply guessed well for a while?')
cut('ghost',7,'box',words=((.5,'a',.26),(3.875,'b',.1)))
cut('notebook',7,'childhood1','If the scholar returned, there would be nothing\nto put in his notebook.',weather='snow')
cut('company',8,'winter4','The light had never bought him anything\nhe could spend. It had been a kind of company.')
cut('remaining',6,'winter2','The company was gone. The hearing remained.',words=((.25,'b',.05),))
cut('keep',6,'winter1','Mostly while sweeping, Haru decided\nto keep listening.',weather='air',fade='out')
# V. The inheritance.
cut('doubt',8,'son1','What troubled him was the suspicion that somewhere\nin his life he must also be the villagers.',fade='in')
cut('memory',6,'childhood4','He too might pinch a child’s ear and offer a plum.')
cut('boy',6,'son2','One day his son tried to tell him something.')
cut('listening',5,'son3')
cut('fatherhood',7,'son3','“Yes, I think you are right about that.\nI don’t think you’ll be able to explain it.”')
cut('decision',8,'son4','“One day you may not even be able to explain it\nto yourself. Will you keep hearing it anyway?”',weather='air')
cut('legacy',6,'realism1','It was the largest inheritance he had to give.',weather='air',fade='out')
# VI. Tea.
cut('last',6,'reverse',words=((.5,'a',.03),))
cut('stopped',6,'black','In the last year of his life, the voice stopped.',card='thought')
cut('morning',8,'ending1','They left the box on its stone.',weather='air',fade='in')
cut('hand',8,'ending2','You stopped showing me a long time ago,\nand I kept listening.')
cut('promise',7,'ending1','Now you have stopped speaking too,\nand I will keep listening.',weather='air')
cut('faith',6,'black','The keeping is the thing.',card='thought')
cut('home',6,'ending3','“Oh, that old thing,” Shizu said.',fade='in')
cut('wind',7,'realism4',weather='air')
cut('eyes',8,'ending4')
cut('unheard',6,'realism1',weather='air')
cut('tea',9,'realism4','“Shizu, would you like some tea?”',fade='out')
cut('room',4,'black')
cut('credits',7,'black','The Keeping',card='end')
cut('tail',2,'black')
FRAMES=SHOTS[-1]['end']
BY_KEY={s['key']:s for s in SHOTS}
assert len(BY_KEY)==len(SHOTS)
STATES={'gift','proof','child'}
for s in SHOTS:
    for at,word,contrast in s['words']:
        assert 0<=contrast<=1 and word in 'ab'
        assert at*FPS+30<=s['end']-s['start']
        assert (s['source'] in STATES)==(s['start']<BY_KEY['summer']['start'])
if __name__=='__main__':
    print(len(SHOTS),'shots',FRAMES/FPS,'seconds')
