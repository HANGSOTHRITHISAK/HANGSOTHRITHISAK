"""Build a standalone preview for the Markdown subset used in this profile."""
import base64, html, re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
variants=root.parent/'optional-motion'

def data(file):
    return 'data:image/svg+xml;base64,'+base64.b64encode(file.read_bytes()).decode()

def inline(s):
    s=html.escape(s).replace('&amp;nbsp;','&nbsp;')
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',s)
    return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)

def render(block):
    s=block.strip()
    if '<picture>' in s:
        paths={'light':root/re.search('src="([^"]+)"',s)[1],
               'dark':root/re.search('srcset="([^"]+)"',s)[1]}
        alt=re.search('alt="([^"]*)"',s)[1]
        cls='art' if 'align=' in s else ('hero' if '<a ' in s else 'footer')
        attrs=f'src="{data(paths["dark"])}" data-light="{data(paths["light"])}"'
        if cls=='art' and variants.is_dir():
            for key,path in paths.items():
                attrs+=f' data-animated-{key}="{data(variants/path.name)}"'
        tag=f'<img class="{cls}" alt="{alt}" {attrs}>'
        if cls=='hero':
            return '<a href="#orbit" title="How the figure-eight orbit works">'+tag+'</a>'
        return tag
    if s.startswith('<img '):
        line=re.sub(r'src="(assets/icons/[^"]+)"',lambda m:'src="'+data(root/m[1])+'"',s)
        return '<p class="tools">'+line+'</p>'
    if s.startswith('## '):return '<h2>'+inline(s[3:])+'</h2>'
    return '<p>'+inline(s)+'</p>'
body='\n'.join(render(s) for s in re.split(r'\n\s*\n',(root/'README.md').read_text(encoding='utf8').strip()))
src="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HANG Sothrithisak · GitHub profile preview</title>
<style>
*{box-sizing:border-box}body{--paper:#0d1117;--ink:#e6edf3;--line:#30363d;--link:#58a6ff;--muted:#adb8c4;background:var(--paper);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;margin:0;padding:18px 16px 40px}
body.light{--paper:white;--ink:#1f2328;--line:#d1d9e0;--link:#0969da;--muted:#57606a}
header,main,aside{max-width:900px;margin:auto}header{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:13px;color:var(--muted);padding:0 0 14px}
button{background:none;border:1px solid var(--line);color:var(--ink);border-radius:6px;font:inherit;padding:6px 10px;cursor:pointer}
main{padding:26px 32px 16px;border:1px solid var(--line);border-radius:7px}
body.narrow main,body.narrow aside{max-width:375px;padding:16px}
.hero,.footer{width:100%;display:block}.art{width:19%;float:right;margin-left:14px;clear:right}
p{margin:0 0 16px}h2{clear:both;font-size:24px;line-height:1.25;border-bottom:1px solid var(--line);margin:24px 0 16px;padding-bottom:8px}
a{color:var(--link);text-decoration:underline;text-underline-offset:2px}a:hover{opacity:.82}aside{display:none;padding:20px 32px}aside:target{display:block}button:hover{border-color:var(--muted)}
.tools{line-height:1.95;margin-top:-8px}.tools img{vertical-align:middle}
@media(max-width:620px){body{padding:12px 8px}main,aside{padding:16px}.art{margin-left:8px}header{font-size:12px}button{padding:5px}}
</style></head><body id="top"><header><span>README.md · V3 preview</span><div>
<button id="motion">Animate research</button> <button id="theme">Light mode</button> <button id="size">Phone width</button></div></header><main>"""+body+"""</main>
<aside id="orbit"><h2>The figure-eight orbit</h2><p>Three equal masses follow the same path under gravity, a third of a period apart. Every time one passes through the center, the other two are on opposite sides of the orbit.</p><p>The Python generator takes 4,800 fourth-order Runge–Kutta steps per orbit and exports 240 positions as SVG keyframes. The animation runs on a 15-second loop.</p>
<p>The ZIP contains the full notes in <code>scripts/ORBIT.md</code> and the simulation in <code>scripts/generate.py</code>.</p>
<a href="#top">Back to profile</a></aside>
<script>
const byId=id=>document.getElementById(id);
const t=byId('theme'),w=byId('size'),m=byId('motion');
const pictures=Array.from(document.querySelectorAll('img[data-light]'));
pictures.forEach(i=>i.dataset.dark=i.src);
let light=false,moving=false;
m.hidden=!pictures.some(i=>i.dataset.animatedDark);
function update(){
 pictures.forEach(i=>{
   const ordinary=light?i.dataset.light:i.dataset.dark;
   const variant=light?i.dataset.animatedLight:i.dataset.animatedDark;
   const url=(moving&&variant)||ordinary;
   if(i.src!==url)i.src=url;
 });
 document.body.classList.toggle('light',light);
 t.textContent=light?'Dark mode':'Light mode';
 m.textContent=moving?'Still research':'Animate research';
}
t.onclick=()=>{light=!light;update()};
m.onclick=()=>{moving=!moving;update()};
w.onclick=()=>{w.textContent=document.body.classList.toggle('narrow')?'Full width':'Phone width'};
</script></body></html>"""
(root/'preview.html').write_text(src,encoding='utf8')
