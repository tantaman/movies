"""Reading breaks and nonverbal cues for the recorded English performance."""
from edit import words, shots

# First line endings for the recorded takes. Leave each noun or verb phrase
# together where possible, even if it makes the two lines unequal in length.
breaks={
    2:'A monk brought it',4:'The elders put it',20:'At seven, Haru drew',
    26:'He married Shizu,',27:'And he knew which light would come on',
    30:'When Haru was thirty,',37:'Haru watched the scholar’s eye',
    42:'is wrong that has left off',
    52:'There was nothing in the world',56:'Haru was no longer a question',
    57:'In winter,',64:'The light had never bought him',67:'Mostly while sweeping,',
    72:'And he would pinch that child’s ear',73:'So when his son came to him',
    77:'One day you may not even',79:'It was the largest inheritance',
    81:'In the last year of his life,',82:'Haru stood beside the box',
    84:'He thought,',85:'a long time ago,',88:'Perhaps he had spent his life',
    89:'with a sound',93:'“Oh, that old thing,” she said,',96:'Somewhere',
}

def word_caption(clarity,name):
    # Give readers the same chance to learn the timbre. Never label the
    # answer, even when the two sounds are easiest to distinguish.
    if clarity<.49:return '[A wooden rasp]'
    if name=='a':return '[A low rasp lingers]'
    return '[A dry, short rasp]'

def finish(cues):
    assert len(cues)==100
    calls={t:(word,level) for t,word,level in words}
    events=[]
    for i,(a,b,text) in enumerate(cues,1):
        if a in calls:
            word,level=calls[a]
            text=word_caption(level,word)
            b=min(a+1.35,cues[i][0])
        else:
            text=' '.join(text.split())
            if i==84:text=text.removesuffix(' a')
            if i==85:text='a '+text
            prefix=breaks.get(i)
            if prefix and text.startswith(prefix+' '):
                text=prefix+'\n'+text[len(prefix)+1:]
            elif len(text)>37:
                text=cues[i-1][2]
        assert all(len(line)<=42 for line in text.splitlines()),(i,text)
        events.append((a,b,text))
    # Check that editing the line wraps never changes what the narrator says.
    def spoken(subtitles):
        return ' '.join(' '.join(s.split()) for _,_,s in subtitles if not s.startswith('['))
    assert spoken(events)==spoken(cues)
    t=shots['crossing']['start']
    events.extend([(1.1,3.6,'[Soft music]'),(t+.08,t+1.94,'[Footsteps in the rain]'),
                   (shots['sweep']['start']+.26,shots['sweep']['start']+1.72,'[A broom brushes the boards]')])
    events.sort()
    # Keep incidental cues out of narration.
    return [event for i,event in enumerate(events) if not (
        event[2].startswith('[') and event[0] not in calls and
        ((i and events[i-1][1]>event[0]) or (i+1<len(events) and events[i+1][0]<event[1])))]
