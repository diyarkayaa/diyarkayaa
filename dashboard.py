import json, os, urllib.request
from pathlib import Path
query = '''{user(login:"diyarkayaa"){
  repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
  contributionsCollection { contributionCalendar {totalContributions weeks {contributionDays {date contributionCount}}} }
}}'''
request=urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":query}).encode(),
    headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json"})
with urllib.request.urlopen(request,timeout=25) as response:
    user=json.load(response)["data"]["user"]
cal=user["contributionsCollection"]["contributionCalendar"]
weeks=cal["weeks"]
cells={(x,y):d["contributionCount"] for x,w in enumerate(weeks) for y,d in enumerate(w["contributionDays"])}
stats=[("AÇIK DEPO",user["repositories"]["totalCount"]),("SON BİR YILDA KATKI",cal["totalContributions"]),("AKTİF GÜN",sum(n>0 for n in cells.values()))]
parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="468" viewBox="0 0 1200 468">
<style>
text{font-family:Arial,sans-serif;font-weight:700;fill:#fff4e9}
.label{font-size:21px;letter-spacing:2px;fill:#ffaab5}
@media(prefers-reduced-motion:no-preference){
.icon{animation:lift 3s infinite ease-in-out}
@keyframes lift{50%{transform:translateY(-8px)}}
.num{animation:pulse 4s ease-in-out infinite}
@keyframes pulse{50%{fill:#ff4257}}
}
</style>
<rect width="1200" height="468" rx="16" fill="#080914"/>
<path d="M0 0H1200L0 160Z" fill="#260e20"/>
<path d="M0 137H1200M0 269H1200" stroke="#652033" stroke-width="2"/>''']
add=parts.append
icons=[
 ('#3178c6','TS'),('#f7df1e','JS'),('#939bcf','php'),('#ac60e1','C#'),('#387ab0','Py')]
for i,(color,label) in enumerate(icons):
    x=170+i*215
    add(f'<g transform="translate({x} 70)"><g class="icon" style="animation-delay:-{i*.55}s">')
    if i==2:
        add(f'<ellipse rx="68" ry="38" fill="{color}"/>')
    elif i==3:
        add(f'<path d="M0 -49L44 -24V24L0 49 -44 24V-24Z" fill="{color}"/>')
    elif i==4:
        for rot,c in [(0,color),(180,"#ffd34e")]:
            add(f'<g transform="rotate({rot})"><path fill="{c}" d="M-23 -24V-34Q-23 -47 0 -47T23 -34V-12Q23 -2 13 -2H-13Q-27 -2 -27 13V23H-34Q-47 23 -47 0T-34 -20H0V-24Z"/><circle cx="-12" cy="-35" r="4" fill="white"/></g>')
    else:
        add(f'<rect x="-42" y="-42" width="84" height="84" rx="6" fill="{color}"/>')
    if i!=4:
        ink="#080914" if i in (1,2) else "white"
        add(f'<text text-anchor="middle" y="15" style="font-size:44px;fill:{ink};font-style:{"italic" if i==2 else "normal"}">{label}</text>')
    add('</g></g>')
for i,(label,n) in enumerate(stats):
    x=200+400*i
    add(f'<text text-anchor="middle" x="{x}" y="205" class="num" font-size="59" style="animation-delay:-{i}s">{n}</text><text text-anchor="middle" x="{x}" y="243" class="label">{label}</text>')
    if i:add(f'<path d="M{x-200} 162v82" stroke="#652033" stroke-width="2"/>')
# Sweep the contribution calendar one row at a time, from the most recent week.
step=1100/(len(weeks)-1)
route=[]
for y in range(7):
    for x in (reversed(range(len(weeks))) if y%2==0 else range(len(weeks))):
        px,py=round(50+x*step),304+y*21
        n=cells.get((x,y),0)
        color=['#241929','#97233c','#d12847','#ff5261','#ffabad'][min(n,4)]
        add(f'<rect x="{px-8}" y="{py-8}" width="16" height="16" rx="4" fill="{color}"/>')
        route.append((px,py))
path="M"+" ".join(f"{x} {y}" for x,y in route)
for i,c in enumerate(['#731331','#aa143c','#df1843','#ff2542','#ff5361','#ffa5a7','#fff5ea']):
    add(f'<g><rect x="-9" y="-9" width="18" height="18" rx="6" fill="{c}"/>')
    if i==6:add('<path d="M-5 -4h3v4h-3zM2 -4h3v4H2z" fill="#080914"/>')
    add(f'<animateMotion path="{path}" dur="26s" begin="-{i*.071:.3f}s" repeatCount="indefinite"/></g>')
add('</svg>')
Path("assets/activity.svg").write_text("\n".join(parts))
