"""Package the art review for offline viewing, preserving original images."""
from pathlib import Path
from base64 import b64encode
from html import escape

film = Path(__file__).resolve().parents[1]
output = film.parents[1]/'renders'/film.name/'film'
sections = [
    ('Realism', 'Generated concept art  /  Visual target', [
        ('realism', 'The view from home, the first reply, the failed light and the last morning')]),
    ('The village', 'Blender  /  Layout and light', [
        ('roofs','The square from above'),('square','From the lane'),
        ('winter','The same view in winter'),('lanterns','Dusk')]),
    ('Haru', 'Blender  /  Character studies', [
        ('family','Three ages in the same indigo'),('young','The boy'),
        ('haru','The father'),('aged','The old man')]),
    ('The story', 'Blender  /  Staging studies', [
        ('arrival','The monk and the elder'),('child-green','The plum'),
        ('shizu','Shizu'),('scholar','The scholar and the witness'),
        ('still','Kindling at dusk'),('tea','On the veranda')]),
    ('The box', 'Blender  /  Practical lights', [
        ('voice-green','Green'),('voice-red','Red'),('voice','After the change'),('snow','The second winter')])
]
page = '''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Haru • Art review 01</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;background:#181816;color:#f6ede0;font:16px system-ui;max-width:1480px;padding:4vw}
header,section{border-top:1px solid #545049;padding:26px 0}header,figcaption{display:flex;align-items:center;justify-content:space-between;gap:12px}
h1,h2{font:normal clamp(32px,4vw,62px) Georgia,serif;margin:0}small,b{font:12px system-ui;color:#d8ab74;letter-spacing:.14em;text-transform:uppercase}
p{color:#ccc4b6;margin:6px 0 21px}article{display:grid;grid-template-columns:1fr 1fr;gap:24px}
figure{margin:0}figure:only-child{grid-column:1/-1}img{display:block;width:100%;cursor:zoom-in}figcaption{justify-content:start;padding:13px 0;color:#e1d7c7}
dialog{width:97vw;max-width:1600px;background:#101010;color:white;border:none;padding:12px}dialog::backdrop{background:#000e}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}
button{font:inherit;background:transparent;color:inherit;padding:.5em 1em;border:1px solid #827867;cursor:pointer}
nav{display:flex;gap:12px;align-items:center;margin-top:8px}span{flex:1}
@media(max-width:740px){article{grid-template-columns:1fr}figcaption,nav{font-size:13px}small{font-size:10px}}
</style><header><h1>Haru</h1><small>Film 001 &nbsp; / &nbsp; Art review 01</small></header>
<p>Select a frame to enlarge it. Use the arrow keys to browse and Escape to close.</p>'''
i=0
for title, subtitle, frames in sections:
    page += f'<section><h2>{title}</h2><p>{subtitle}</p><article>'
    for name, caption in frames:
        i+=1
        path = (film/'art' if name=='realism' else output/'plates')/(name+'.png')
        data=b64encode(path.read_bytes()).decode()
        label=escape(caption)
        page+=f'<figure><img tabindex="0" role="button" alt="{label}" src="data:image/png;base64,{data}"><figcaption><b>{i:02}</b> {label}</figcaption></figure>'
    page+='</article></section>'
page+='''<dialog><img alt="Enlarged study"><nav><button aria-label="Previous">←</button><span></span><button aria-label="Next">→</button><button>Close</button></nav></dialog>
<script>
const frames=[...document.querySelectorAll('figure img')], modal=document.querySelector('dialog');
let i=0;
function show(n){
 i=(n+frames.length)%frames.length;
 modal.querySelector('img').src=frames[i].src;
 modal.querySelector('span').textContent=frames[i].nextElementSibling.textContent;
 if(!modal.open)modal.showModal();
}
frames.forEach((img,n)=>{img.onclick=()=>show(n);img.onkeydown=e=>{if(e.key==='Enter')show(n)}});
const [prev,next,done]=modal.querySelectorAll('button');
prev.onclick=()=>show(i-1);next.onclick=()=>show(i+1);
done.onclick=modal.querySelector('img').onclick=()=>modal.close();
modal.onkeydown=e=>{if(e.key==='ArrowLeft')prev.click();if(e.key==='ArrowRight')next.click()};
</script></html>'''
(output/'review.html').write_text(page)
print(i,'studies')
