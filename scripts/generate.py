"""Rebuild both orbital mastheads. Python 3.9+, no packages required."""
from pathlib import Path
from math import sin, cos, tau, hypot, radians
import random, json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'
OUT.mkdir(exist_ok=True)
NAME=json.loads((ROOT/'scripts/lettering.json').read_text())
DURATION=15  # seconds per revolution
ANGLE=-21    # rotate the diagram in degrees
LOCATION='PHNOM PENH, CAMBODIA'
THEMES={
 'dark':('#0d1117','#f3efe6','#dbb878','#9faebc'),
 'light':('#ffffff','#1b2027','#926022','#506073')
}
# Equal-mass figure-eight initial conditions, G = m = 1.
# Chenciner & Montgomery (2000), A remarkable periodic solution of the
# three-body problem in the case of equal masses. https://annals.math.princeton.edu/articles/12364
PERIOD=6.32591398
N=240
def rhs(y):
 a=list(y[6:])+[0.0]*6
 for i in range(0,6,2):
  for j in range(i+2,6,2):
   dx,dy=y[j]-y[i],y[j+1]-y[i+1]
   r3=hypot(dx,dy)**3
   for k,v in enumerate((dx/r3,dy/r3)):
    a[6+i+k]+=v
    a[6+j+k]-=v
 return a

def orbit():
 x,y=0.97000436,-0.24308753
 u,v=0.466203685,0.43236573
 start=[x,y,-x,-y,0,0,u,v,u,v,-2*u,-2*v]
 q=start[:]
 def advance(d,h): return [z+h*b for z,b in zip(q,d)]
 h=PERIOD/N/20
 samples=[]
 for i in range(N):
  samples.append(q[:6])
  for _ in range(20):
   a=rhs(q); b=rhs(advance(a,h/2)); c=rhs(advance(b,h/2)); d=rhs(advance(c,h))
   q=advance([j+2*k+2*l+m for j,k,l,m in zip(a,b,c,d)],h/6)
 err=max(abs(z-w) for z,w in zip(q,start))
 assert err<1e-5,err
 print("Maximum period closure error:",err)
 return samples
states=orbit()
def position(n,body=0):
 q=states[n%N]; x,y=q[2*body:2*body+2]; a=radians(ANGLE)
 return (187*(x*cos(a)-y*sin(a)),187*(x*sin(a)+y*cos(a)))
# A phase shift of one third of the period gives the other bodies.
phases=[0,80,160]
assert max(min(hypot(position(n+ph)[0]-position(n,j)[0],position(n+ph)[1]-position(n,j)[1]) for ph in phases) for n in range(N) for j in range(3))<.001

def hero(theme):
 bg,ink,gold,silver=THEMES[theme]
 rng=random.Random(15)
 svg=[]
 add=svg.append
 add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="320" viewBox="0 0 1000 320" role="img" aria-labelledby="name descr">
<title id="name">HANG Sothrithisak · Phnom Penh, Cambodia</title>
<desc id="descr">Three equal masses trace a repeating figure-eight orbit under gravity.</desc>
<defs><radialGradient id="light"><stop stop-color="{gold}" stop-opacity=".52"/><stop offset="1" stop-color="{gold}" stop-opacity="0"/></radialGradient>
<path id="star" d="M0 -1 Q.06 -.08 .8 0 Q.06 .08 0 1 Q-.06 .08 -.8 0 Q-.06 -.08 0 -1Z"/>
</defs>
<style>
@keyframes travel {{''')
 for i in range(N+1):
  x,y=position(i)
  add(f'{100*i/N:.4f}%{{transform:translate({x:.3f}px,{y:.3f}px)}}')
 add(f'''}} .moving{{animation:travel {DURATION}s linear infinite}}
@media (prefers-reduced-motion: reduce){{.moving{{animation:none}}}}
</style>
<rect width="1000" height="320" fill="{bg}"/>
<g fill="{ink}"><path transform="translate(26 116)" d="{NAME[0]}"/>
<path transform="translate(21 208)" d="{NAME[1]}"/></g>
<use href="#star" fill="{gold}" transform="translate(38 258) scale(14)"/>
<text x="60" y="266" font-family="monospace" font-size="24" letter-spacing="3.0" fill="{gold}">{LOCATION}</text>
<g transform="translate(749 159)">''')
 def line(x,y,u,v,opacity=.3,color=silver,width=.72):
  add(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{color}" opacity="{opacity}" stroke-width="{width}"/>')
 def circle(x,y,r,col,op=1):
  add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{col}" opacity="{op:.3f}"/>')
 for i in range(236):
  x,y=rng.uniform(-255,240),rng.uniform(-150,150)
  circle(x,y,rng.choice([.5,.7,.95,1.2]),silver,rng.uniform(.14,.73)*min(1,(246-x)/38,(161-abs(y))/30,(x+255)/50))
 for x,y,r in [(-173,-82,6),(165,85,8),(201,-47,4),(-119,-97,3),(-208,61,5),(65,-122,4),(48,109,3)]:
  add(f'<use href="#star" fill="{gold}" transform="translate({x} {y}) scale({r})"/>')
 for r,op in [(137,.46),(129,.25),(86,.23),(44,.28)]:
  add(f'<circle r="{r}" stroke="{silver}" fill="none" stroke-width=".75" opacity="{op}" '+('stroke-dasharray="2 5"' if r<100 else '')+'/>')
 for i in range(120):
  a=tau*i/120
  r=145 if i%10==0 else 141 if i%5==0 else 139
  line(134*cos(a),134*sin(a),r*cos(a),r*sin(a),.76 if i%5==0 else .42,gold if i%10==0 else silver,1)
 line(0,-155,0,155,.34); line(-222,0,222,0,.34)
 for x in [-222,222]:line(x,-4,x,4,.6)
 add(f'<path fill="none" stroke="{gold}" stroke-width="1.45" opacity=".78" d="M'+' '.join('%.2f,%.2f'%position(i) for i in range(N))+'Z"/>')
 for k,phase in enumerate(phases):
  color=[gold,ink,silver][k]
  def start(p):
   x,y=position(round(p))
   add(f'<g class="moving" transform="translate({x:.2f} {y:.2f})" style="animation-delay:{-DURATION*(p%N)/N:.5f}s">')
  for j in range(48,0,-1):
   start(phase+8-j*.24)
   circle(0,0,3.2-j*.043,color,.9*(1-j/49)**1.35)
   add('</g>')
  start(phase+8)
  circle(0,0,27,'url(#light)',.66)
  circle(0,0,9,bg);circle(0,0,7.6,color)
  circle(-1.6,-2,3.6,ink,.45)
  add('</g>')
 add('</g></svg>')
 (OUT/f'orbit-{theme}.svg').write_text('\n'.join(svg),encoding='utf8')

for mode in THEMES:hero(mode)

# Small conceptual diagrams. They do not encode benchmark measurements.
def vignette(kind,theme):
 bg,ink,gold,slate=THEMES[theme]
 parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 110" width="180" height="110" fill="none" stroke-linecap="round" stroke-linejoin="round">']
 def line(points,col=slate,width=1,opacity=1,dash='none'):
  parts.append('<polyline points="'+' '.join('%.2f,%.2f'%p for p in points)+f'" stroke="{col}" stroke-width="{width}" opacity="{opacity}" stroke-dasharray="{dash}"/>')
 def dot(x,y,r,col,fill=bg):
  parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{col}" fill="{fill}" stroke-width="1.4"/>')
 if kind=='transfer':
  for x in range(18,171,12):
   line([(x,22),(x,90)],slate,.6,.22)
  line([(12,91),(171,91)],slate,.9)
  for c,m,s,amp in [(ink,63,19,68),(gold,112,23,52)]:
   line([(m,91),(m,91-amp)],c,.8,.9,'2 4')
   line([(x,91-amp*2.718281828**(-.5*((x-m)/s)**2)) for x in range(12,171)],c,2)
   dot(m,91-amp,3,c,c)
 elif kind=='selection':
  for x in range(9):
   for y in range(5):
    X,Y=25+x*16,23+y*16
    if (x,y) in [(0,3),(2,1),(4,4),(5,0),(6,2),(8,3)]:
     dot(X,Y,6.3,gold)
     dot(X,Y,2.1,gold,gold)
    else:dot(X,Y,1.6,slate,slate)
 elif kind=='feedback':
  line([(22,55),(51,55),(77,24),(116,24),(141,55),(162,55)],gold,1.7)
  line([(51,55),(77,86),(116,86),(141,55)],slate,1.45,1,'3 4')
  for x,y in [(22,55),(51,55),(77,24),(116,24),(141,55),(162,55)]:
   dot(x,y,4.6,gold,gold if x in [22,162] else bg)
  dot(77,86,4.6,slate)
  for k in [-1,1]:line([(111,86-k*5),(121,86+k*5)],ink,1.8)
 parts.append('</svg>')
 (OUT/f'{kind}-{theme}.svg').write_text('\n'.join(parts),encoding='utf8')
for mode in THEMES:
 for kind in ('transfer','selection','feedback'):vignette(kind,mode)

# Default is the original still set. --motion switches only the three miniatures.
import sys
def motion(kind,svg):
    if kind == 'feedback':
        css = """
        @keyframes clean {
          0%,8% {transform:translate(22px,55px);opacity:0}
          11% {opacity:1}
          19% {transform:translate(51px,55px)}
          34% {transform:translate(77px,24px)}
          50% {transform:translate(116px,24px)}
          65% {transform:translate(141px,55px)}
          73% {transform:translate(162px,55px);opacity:1}
          79%,100% {transform:translate(162px,55px);opacity:0}
        }
        @keyframes mixed {
          0%,19% {transform:translate(51px,55px);opacity:0}
          22% {opacity:1}
          34% {transform:translate(77px,86px)}
          49% {transform:translate(116px,86px);opacity:1}
          53%,100% {transform:translate(116px,86px);opacity:0}
        }
        .signal{animation:clean 7.5s linear infinite}.bad{animation-name:mixed}
        """
        for cls in ['signal','signal bad']:
            svg += f'<g class="{cls}" opacity="0"><circle r="9" fill="{gold}" opacity=".28"/><circle r="3.2" fill="{ink}"/></g>'
    elif kind == 'selection':
        css = """
        @keyframes pick {0%,15%,100% {opacity:.19} 24%,76% {opacity:1}}
        .pick {animation:pick 8s ease-in-out infinite}
        """
        import re
        order=iter(range(6))
        def highlight(m):
            return f'<g class="pick" style="animation-delay:{next(order)*.34}s">{m[0]}</g>'
        svg=re.sub(r'<circle [^>]+r="6.3"[^>]+/>',highlight,svg)
    else:
        css = """
        @keyframes drift {0%,100%{transform:translateX(0)} 50%{transform:translateX(-21px)}}
        .drift{animation:drift 10s ease-in-out infinite}
        """
        idx=svg.index('<polyline points="112.00,91.00')
        svg=svg[:idx]+'<g class="drift">'+svg[idx:]+'</g>'
    return svg+'<style>@media (prefers-reduced-motion:no-preference){'+css+'}</style></svg>'

def horizon(theme):
    bg,ink,gold,silver=THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 54" width="1000" height="54">
    <style>@media (prefers-reduced-motion:no-preference){{
    @keyframes glow{{0%,100%{{opacity:.5}}50%{{opacity:1}}}}
    .glow{{animation:glow 7.5s ease-in-out infinite}}}}</style>
    <defs>
    <linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="40" x2="960"><stop stop-color="{gold}" stop-opacity="0"/><stop offset=".5" stop-color="{gold}"/><stop offset="1" stop-color="{gold}" stop-opacity="0"/></linearGradient>
    </defs>
    <path d="M40 27H441M559 27H960" stroke="url(#fade)" stroke-width="1.15"/>
    <g fill="{gold}"><circle cx="453" cy="27" r="1.7"/><circle cx="547" cy="27" r="1.7"/>
    <path d="M470 23l4 4-4 4-4-4zM530 23l4 4-4 4-4-4z"/>
    <path class="glow" d="M500 7Q502 25 516 27Q502 29 500 47Q498 29 484 27Q498 25 500 7"/></g>
    </svg>'''

for mode in THEMES:
    bg,ink,gold,silver=THEMES[mode]
    (OUT/f'horizon-{mode}.svg').write_text(horizon(mode),encoding='utf8')
    for kind in ['feedback','selection','transfer']:
        file=OUT/f'{kind}-{mode}.svg'
        if '--still' not in sys.argv:
            file.write_text(motion(kind,file.read_text(encoding='utf8').split('</svg>')[0]),encoding='utf8')
