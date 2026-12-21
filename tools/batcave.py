"""Builds every picture in the README. Plain Python, nothing to install.
   python3 tools/batcave.py            rebuild from saved numbers
   python3 tools/batcave.py --refresh  fetch fresh GitHub numbers first (needs `gh` or GH_TOKEN)"""
import base64, collections, datetime, json, math, random, re, subprocess, sys
from html import escape
from pathlib import Path
R=Path(__file__).resolve().parent.parent; SRC=R/'tools/src'; OUT=R/'assets/cave'; OUT.mkdir(parents=True,exist_ok=True)
USER='Neverfinished005'
b64=lambda f:base64.b64encode((SRC/f).read_bytes()).decode()
font=lambda n,f,k:f'@font-face{{font-family:{n};src:url(data:font/{k};base64,{b64(f)}) format("{k}")}}'

# ---------- numbers ----------
def ask(q):
    r=subprocess.run(['gh','api','graphql','-f','query='+q],capture_output=True,text=True,check=True); return json.loads(r.stdout)['data']['user']
if '--refresh' in sys.argv or not (SRC/'data.json').exists():
    uid=ask('{user(login:"%s"){id}}'%USER)['id']
    d=ask("""{user(login:"%s"){createdAt followers{totalCount} pullRequests{totalCount} issues{totalCount} repositoriesContributedTo{totalCount} all:repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
      contributionsCollection{totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount primaryLanguage{name} languages(first:20){edges{size node{name}}} defaultBranchRef{target{... on Commit{history(first:100,author:{id:"%s"}){nodes{authoredDate}}}}}}}}}"""%(USER,uid))
    (SRC/'data.json').write_text(json.dumps(d))
D=json.loads((SRC/'data.json').read_text()); ICON=json.loads((SRC/'icons.json').read_text())

# ---------- pixel bats ----------
def bits(rows,x,y,s):
    d=''
    for j,row in enumerate(rows):
        i=0
        while i<len(row):
            if row[i] in '1#':
                n=i
                while n<len(row) and row[n] in '1#': n+=1
                d+=f'M{x+i*s:g} {y+j*s:g}h{(n-i)*s:g}v{s:g}h{-(n-i)*s:g}z'; i=n
            else: i+=1
    return d
BATUP=['.##.......##.','####.#.#.####','#############','..#########..','....#####....','......#......']
BATDN=['.....#.#.....','...#######...','.###########.','####.###.####','##....#....##','#...........#']


# ---------- shell ----------
CARD,EDGE,TXT,DIM,BLUE,WARM='#000000','#22252d','#dfe6f5','#9dacca','#9dbcf2','#ffb45e'
SANS=font('G','geist-400.woff2','woff2')+font('H','geist-500.woff2','woff2'); MONO=font('M','mono.woff2','woff2')
BASE=f'text{{font-family:G,-apple-system,Segoe UI,sans-serif;font-size:22px;fill:{TXT}}}.h{{font-family:H,-apple-system,sans-serif}}.m{{font-family:M,ui-monospace,Menlo,monospace;white-space:pre}}.q{{fill:{DIM}}}.b{{fill:{BLUE}}}.w{{fill:{WARM}}}'
def svg(name,w,h,body,css='',label=''):
    (OUT/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label,True)}"><title>{escape(label)}</title><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>')
def T(x,y,t,c='',z=22,e=''): return f'<text x="{x:g}" y="{y:g}" class="{c}" style="font-size:{z}px"{e}>{t}</text>'
END,MID=' text-anchor="end"',' text-anchor="middle"'
card=lambda x,y,w,h,r=10:f'<rect x="{x+.75}" y="{y+.75}" width="{w-1.5}" height="{h-1.5}" rx="{r}" fill="{CARD}" stroke="{EDGE}" stroke-width="1.5"/>'
ico=lambda n,x,y,s,c:f'<path transform="translate({x:g} {y:g}) scale({s/24:g})" fill="{c}" d="{ICON[n]}"/>'

# ---------- sections ----------
def about():
    k=lambda t:f'<tspan class="b">{t}</tspan>:'; s=lambda t:f'<tspan class="w">"{t}"</tspan>'; a=lambda *t:'['+', '.join(map(s,t))+']'
    L=['<tspan fill="#ef7a52">const</tspan> rudra = {',f'  {k("role")} {s("Aspiring Software Developer")},',f'  {k("location")} {s("Vadodara, Gujarat, India")},','',f'  {k("building")} {a("ML models","Databases","Apps")},','',f'  {k("learning")} [',f'    {s("Machine Learning")}, {s("DSA")},',f'    {s("SQL")}, {s("Mobile Apps")}','  ],','',f'  {k("tech")} {{',f'    {k("languages")} {a("Python","Java","C++")},',f'    {k("web")} {a("React","TypeScript")},',f'    {k("mobile")} {a("Flutter")},',f'    {k("database")} {a("PostgreSQL")}','  },','',f'  {k("openTo")} {s("SDE and ML / AI roles")}','};']
    b=card(0,0,574,614)+''.join(T(28,50+i*28.4,t,'m',18.5) for i,t in enumerate(L))+f'<rect class="cu" x="58" y="{50+19*28.4-17:.0f}" width="10" height="21" fill="{WARM}"/>'
    b+=card(0,632,574,148)+f'<path d="M1 642V770" stroke="{WARM}" stroke-width="3"/>'+T(30,680,'“I like practical things that work,','h b',24)+T(30,714,'and I’m always learning the next one.”','h b',24)+T(544,754,'Rudra','q',20,END)
    # the hero scene again, framed close like a window
    h=(OUT/'hero.svg').read_text(); css=re.search(r'<style>(.*?)</style>',h,re.S).group(1); art=h[h.index('</style>')+8:-6]
    b+=f'<clipPath id="ar"><rect x="592" width="408" height="780" rx="10"/></clipPath><g clip-path="url(#ar)"><svg x="592" width="408" height="780" viewBox="348 205 370 707" preserveAspectRatio="xMidYMid slice">{art}</svg></g><rect x="592.75" y=".75" width="406.5" height="778.5" rx="10" fill="none" stroke="{EDGE}" stroke-width="1.5"/>'
    svg('about',1000,780,b,BASE+SANS+MONO+css+'.cu{animation:cu 1.1s steps(1) infinite}@keyframes cu{50%{opacity:0}}','About me: Rudra Vable, Aspiring Software Developer in Vadodara, Gujarat, India. Building ML models, databases and apps. Learning machine learning, DSA, SQL and mobile apps. Open to SDE and ML / AI roles.')
def badge(name,t,fill,icon=None,fg='#fff'):
    w=round(len(t)*15.2+44+(36 if icon else 0)); b=f'<rect x=".75" y=".75" width="{w-1.5}" height="50.5" rx="5" fill="{fill}" stroke="{"#3a3f4c" if fill=="#000000" else fill}" stroke-width="1.5"/>'+(ico(icon,20,14,24,fg) if icon else '')+f'<text x="{58 if icon else 22}" y="33.5" class="h" textLength="{len(t)*15.2:.0f}" style="font-size:19px;fill:{fg}">{t.upper()}</text>'
    svg(name,w,52,b,BASE+SANS,t); return w
def stack():
    C=[('Python','#5a9fd4'),('Java','#f0913a'),('C++','#6ba4e0'),('JavaScript','#f5dc4b'),('TypeScript','#4a90e2'),('React','#61dafb'),('Flutter','#54c5f8'),('HTML5','#f06529'),('CSS3','#a57be8'),('PostgreSQL','#7ba7dd'),('Git','#f4553a'),('Vercel','#ffffff')]
    b=''
    for i,(n,c) in enumerate(C):
        x=(i%6)*168; y=i//6*150; b+=f'<g class="ic" style="animation-delay:{i*.3:.1f}s">{card(x+38,y+4,84,84,18)}{ico(n,x+58,y+24,44,c)}</g>'+T(x+80,y+120,n,'q',20,MID)
    svg('stack',1000,284,b,BASE+SANS+'.ic{animation:ic 5s ease-in-out infinite}@keyframes ic{0%,30%,100%{transform:none}15%{transform:translateY(-4px)}}','Tech stack: '+', '.join(n for n,_ in C))
PROJECTS=[('agentos','AgentOS','Python',['Runtime safety guard for','LangChain and Python agents']),('orbitgaurd','OrbitGaurd','TypeScript',['3D space situational awareness','for collision avoidance']),('demandanalyzer','Demand Analyzer','JavaScript',['ML forecasting of seasonal','sales and demand']),('repoverse','Repoverse','JavaScript',['Bat-Signal map of 1,450+','useful open-source repos']),('virtual-office','Virtual Office','JavaScript',['Pixel-art office for teams:','tasks, issues and GitHub PRs']),('commerceguard','CommerceGuard','Python',['Payment reconciliation and','delivery analytics'])]
LC={'Python':'#ffc983','TypeScript':'#f08a45','JavaScript':'#c2553a','HTML':'#8fb0ea','CSS':'#8fb0ea','PHP':'#4d6190','Other':'#3b4767'}
def projects():
    for i,(f,name,lang,desc) in enumerate(PROJECTS):
        x=0 if i%2==0 else 9
        b=card(x,0,491,186)+T(x+28,50,name,'h b',28)+T(x+28,90,desc[0],'',22)+T(x+28,119,desc[1],'',22)+f'<circle cx="{x+36}" cy="153" r="8" fill="{LC[lang]}"/>'+T(x+54,160,lang,'q',20)+f'<g class="go" fill="none" stroke="{WARM}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M{x+430} 153h28m-10 -10l10 10l-10 10"/></g>'
        svg('p-'+f,500,204,b,BASE+SANS+f'.go{{animation:go 4.2s ease-in-out {i*.35:.2f}s infinite}}@keyframes go{{0%,60%,100%{{transform:none}}80%{{transform:translateX(6px)}}}}',f'{name}: {" ".join(desc)}. {lang}.')
cal=D['contributionsCollection']['contributionCalendar']; days=[d for w in cal['weeks'] for d in w['contributionDays']]; NODES=D['repositories']['nodes']
joined=datetime.date.fromisoformat(D['createdAt'][:10]); years=(datetime.date.fromisoformat(days[-1]['date'])-joined).days//365
sizes=collections.Counter()
for r in NODES:
    for e in r['languages']['edges']: sizes[e['node']['name']]+=e['size']
def donut(cx,cy,items):
    tot=sum(v for _,v in items); a=0; b=''; r=62; c=2*math.pi*r
    for n,v in items: q=v/tot; b+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LC[n]}" stroke-width="34" stroke-dasharray="{max(1,q*c-2.5):.1f} {c:.1f}" stroke-dashoffset="{-a*c:.1f}" transform="rotate(-90 {cx} {cy})"/>'; a+=q
    return b
def legend(x,y,items,val):
    return ''.join(f'<rect x="{x}" y="{y+i*36-16}" width="19" height="19" rx="2" fill="{LC[n]}"/>'+T(x+30,y+i*36,n,'',20)+T(x+206,y+i*36,val(v),'q',20,END) for i,(n,v) in enumerate(items))
def top5(counter):
    a=[(n,v) for n,v in counter.most_common() if n in LC][:4]; rest=sum(counter.values())-sum(v for _,v in a); return a+([('Other',rest)] if rest else [])
def nice(m):
    for s in(1,2,5,10,20,25,50,100,200,250,500,1000):
        if m/s<=5: return s
def analytics():
    # profile card with a month by month curve
    b=card(0,0,1000,300)+T(34,54,f'{USER} (Rudra Vable)','h b',28)
    for i,(v,t) in enumerate([(f"{cal['totalContributions']:,}",'contributions last year'),(D['all']['totalCount'],'public repos'),(D['followers']['totalCount'],'followers'),(years,f'years on GitHub')]): b+=T(34,112+i*46,v,'h w',24)+T(96,112+i*46,t,'',21)
    mo=collections.OrderedDict()
    for d in days: mo[d['date'][:7]]=mo.get(d['date'][:7],0)+d['contributionCount']
    V=list(mo.items())[-12:]; st=nice(max(v for _,v in V)); mx=st*math.ceil(max(v for _,v in V)/st); x0,x1,y0,y1=410,930,90,244
    P=[(x0+(x1-x0)*i/11,y1-(y1-y0)*v/mx) for i,(_,v) in enumerate(V)]
    d=f'M{P[0][0]:.0f} {P[0][1]:.1f}'+''.join(f'C{(p[0]+q[0])/2:.1f} {p[1]:.1f} {(p[0]+q[0])/2:.1f} {q[1]:.1f} {q[0]:.1f} {q[1]:.1f}' for p,q in zip(P,P[1:]))
    b+=f'<linearGradient id="ag" x2="0" y2="1"><stop stop-color="{WARM}" stop-opacity=".85"/><stop offset="1" stop-color="#c2553a" stop-opacity=".25"/></linearGradient>'
    for v in range(0,mx+1,st): yy=y1-(y1-y0)*v/mx; b+=f'<path d="M{x0} {yy:.1f}H{x1}" stroke="{EDGE}" stroke-width="1.5"/>'+T(x1+14,yy+6,v,'q',17)
    b+=f'<path d="{d}V{y1}H{x0}Z" fill="url(#ag)"/><path class="ln" pathLength="100" d="{d}" fill="none" stroke="{WARM}" stroke-width="3"/>'+T(966,54,'contributions by month','q',18,END)
    for i,(m,_) in enumerate(V):
        if i%2==1: b+=T(P[i][0],272,f'{datetime.date.fromisoformat(m+"-01"):%b}','q',17,MID)
    # languages by repo
    A=top5(collections.Counter(r['primaryLanguage']['name'] for r in NODES if r['primaryLanguage'])); b+=card(0,318,491,276)+T(34,370,'Top Languages by Repo','h b',26)+legend(34,418,A,str)+donut(385,458,A)
    # commits by hour, India time
    H=[0]*24
    for r in NODES:
        for c in ((r['defaultBranchRef'] or {}).get('target') or {}).get('history',{}).get('nodes',[]): H[(datetime.datetime.fromisoformat(c['authoredDate'].replace('Z','+00:00')).astimezone(datetime.timezone(datetime.timedelta(hours=5.5)))).hour]+=1
    b+=card(509,318,491,276)+T(543,370,'Commits by Hour (IST)','h b',26); st=nice(max(H)); mx=st*math.ceil(max(H)/st); gx,gy,gh=584,546,140
    for v in range(0,mx+1,st): yy=gy-gh*v/mx; b+=f'<path d="M{gx} {yy:.1f}H970" stroke="{EDGE}" stroke-width="1.5"/>'+T(gx-10,yy+6,v,'q',17,END)
    for i,v in enumerate(H): b+=f'<rect class="ba" x="{gx+4+i*16:.0f}" y="{gy-gh*v/mx:.1f}" width="12" height="{gh*v/mx:.1f}" rx="1.5" fill="{WARM}" style="animation-delay:{i*.12:.2f}s"/>'+(T(gx+10+i*16,572,i,'q',17,MID) if i in(0,6,12,18,23) else '')
    # totals
    b+=card(0,612,491,276)+T(34,664,'Stats','h b',26)
    for i,(t,v) in enumerate([('Stars',sum(r['stargazerCount'] for r in NODES)),('Commits, last year',D['contributionsCollection']['totalCommitContributions']),('Pull requests',D['pullRequests']['totalCount']),('Issues',D['issues']['totalCount']),('Contributed to',D['repositoriesContributedTo']['totalCount'])]): b+=T(34,712+i*36,t,'',20)+T(290,712+i*36,v,'h w',21,END)
    b+=ico('GitHub',327,698,116,BLUE)
    A=top5(sizes); tot=sum(v for _,v in A); b+=card(509,612,491,276)+T(543,664,'Top Languages by Code','h b',26)+legend(543,712,A,lambda v:f'{v/tot*100:.0f}%')+donut(894,752,A)
    svg('analytics',1000,888,b,BASE+SANS+'.ln{stroke-dasharray:100;animation:ln 3s ease-out}@keyframes ln{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}.ba{animation:ba 5s ease-in-out infinite}@keyframes ba{0%,30%,100%{fill:#ffb45e}15%{fill:#ffe0b0}}',f"GitHub analytics: {cal['totalContributions']} contributions in the last year, {D['all']['totalCount']} public repos. Commits by hour: {H}")
# ---------- hero ----------
def hero():
    rnd=random.Random(7); k=1000/736
    img=lambda f:f'data:image/jpeg;base64,{b64(f)}'
    scr=[(172,547,228,598),(240,541,299,597),(181,613,237,659),(250,611,296,648),(263,667,291,689),(420,617,464,666),(482,540,564,597),(582,517,719,592),(485,618,564,668),(580,616,688,678),(13,613,77,673),(96,620,143,670)]
    s=''
    for i,(x,y,X,Y) in enumerate(scr):
        w,h=X-x,Y-y; g=''
        for _ in range(int(w*h/150)):
            bw=rnd.choice([3,6,9,12]); a=x+rnd.randrange(0,max(1,w-bw),3); b=y+rnd.randrange(2,h-2,4)
            c=rnd.choice(['#ffd98a','#ffb45e','#ff7a3c','#1a1420','#1a1420','#fff2c4'])
            g+=f'<rect class="k" x="{a}" y="{b}" width="{bw}" height="2" fill="{c}" style="animation-duration:{rnd.uniform(.7,3.4):.2f}s;animation-delay:-{rnd.uniform(0,4):.2f}s"/>'
        s+=f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">{g}<rect class="sc" x="{x}" y="{y-14}" width="{w}" height="12" fill="#fff" opacity=".2" style="--h:{h+16}px;animation-duration:{rnd.uniform(2.6,5):.1f}s"/><rect class="fl" x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffb45e" style="animation-delay:-{rnd.uniform(0,6):.1f}s"/></svg>'
    leds=''.join(f'<rect class="bl" x="{x}" y="{y}" width="3" height="3" fill="{c}" style="animation-duration:{rnd.uniform(.5,2.2):.2f}s"/>' for x,y,c in [(18,561,'#ff4a2e'),(30,592,'#ff4a2e'),(42,592,'#ff7a3c'),(24,527,'#ff4a2e'),(533,780,'#ff7a3c'),(537,780,'#ff4a2e'),(585,747,'#ff7a3c'),(651,734,'#7dffa0'),(66,735,'#8fc3ff'),(66,742,'#8fc3ff'),(84,760,'#8fc3ff'),(190,684,'#ffb45e'),(206,684,'#ff7a3c'),(222,690,'#ffb45e')])
    drips=''.join(f'<rect class="dr" x="{x}" y="{y}" width="2" height="9" fill="#9db8e4" style="--f:{f}px;animation-duration:{d}s;animation-delay:-{q}s"/>' for x,y,f,d,q in [(381,404,190,3.1,.4),(368,398,180,4.3,2),(290,402,170,5.2,1.2),(440,284,260,3.7,2.8),(46,362,240,4.8,3.3),(523,130,420,5.6,.9),(256,392,190,6.1,4)])
    motes=''.join(f'<rect class="mo" x="{rnd.randrange(130,720)}" y="{rnd.randrange(560,860)}" width="2" height="2" fill="#ffb45e" style="animation-duration:{rnd.uniform(7,15):.1f}s;animation-delay:-{rnd.uniform(0,15):.1f}s"/>' for _ in range(26))
    def flyer(i,s,dur,delay): return f'<g class="fy f{i}" style="animation-duration:{dur}s;animation-delay:{delay}s"><path class="u" fill="#0a0b14" d="{bits(BATUP,0,0,s)}"/><path class="u v" fill="#0a0b14" d="{bits(BATDN,0,0,s)}"/></g>'
    bats=flyer(1,2.4,13,-1)+flyer(2,1.6,17,-6)+flyer(3,1.9,15,-10)+flyer(1,1.3,19,-13)
    css=f'''
.k{{animation:k 2s steps(1) infinite}}@keyframes k{{0%{{opacity:0}}45%{{opacity:.95}}}}
.sc{{animation:sc 4s linear infinite}}@keyframes sc{{to{{transform:translateY(var(--h))}}}}
.fl{{opacity:.03;animation:fl 6s steps(1) infinite}}@keyframes fl{{0%,100%{{opacity:.02}}31%{{opacity:.16}}33%{{opacity:.02}}35%{{opacity:.12}}37%{{opacity:.03}}70%{{opacity:.08}}}}
.dr{{opacity:0;animation:dr 4s cubic-bezier(.6,0,1,.7) infinite}}@keyframes dr{{0%,35%{{opacity:0;transform:none}}45%{{opacity:.8;transform:none}}92%{{opacity:.6}}100%{{opacity:0;transform:translateY(var(--f))}}}}
.mo{{opacity:0;animation:mo 10s linear infinite}}@keyframes mo{{20%{{opacity:.7}}80%{{opacity:.4}}100%{{opacity:0;transform:translate(26px,-120px)}}}}
.c1,.c2{{animation:dg 26s linear infinite}}.c2{{animation-delay:-13s}}@keyframes dg{{from{{transform:translateX(-38px)}}to{{transform:translateX(38px)}}}}
.c2o{{animation:co 26s linear infinite;animation-delay:-13s}}@keyframes co{{0%,100%{{opacity:0}}50%{{opacity:1}}}}
.li{{opacity:0;animation:li 11s linear infinite}}@keyframes li{{0%,61%{{opacity:0}}61.5%{{opacity:.75}}62.3%{{opacity:.1}}63%{{opacity:.6}}66%,100%{{opacity:0}}}}
.cp{{transform-origin:374px 632px;animation:cp 5.5s ease-in-out infinite alternate}}@keyframes cp{{from{{transform:skewX(-1deg)}}to{{transform:skewX(1.3deg) scaleX(1.012)}}}}
.fy{{animation:fy 14s linear infinite}}@keyframes fy{{0%{{transform:translate(270px,470px)}}30%{{transform:translate(390px,400px)}}60%{{transform:translate(480px,330px)}}100%{{transform:translate(640px,215px)}}}}
.f2{{animation-name:fz}}@keyframes fz{{0%{{transform:translate(610px,430px)}}50%{{transform:translate(460px,360px)}}100%{{transform:translate(330px,300px)}}}}
.f3{{animation-name:fx}}@keyframes fx{{0%{{transform:translate(290px,350px)}}50%{{transform:translate(470px,455px)}}100%{{transform:translate(640px,390px)}}}}
.u{{animation:u .36s steps(1) infinite}}.v{{animation-delay:-.18s}}@keyframes u{{0%{{opacity:1}}50%{{opacity:0}}}}
.fog{{animation:fog 22s ease-in-out infinite alternate}}.fog2{{animation-duration:31s;animation-direction:alternate-reverse}}@keyframes fog{{from{{transform:translateX(-160px)}}to{{transform:translateX(160px)}}}}
.gw{{animation:gw 4.8s ease-in-out infinite alternate}}@keyframes gw{{from{{opacity:.25}}to{{opacity:.7}}}}
@media (prefers-reduced-motion:reduce){{.k,.v,.c2o{{opacity:0}}}}'''
    b=f'<defs><image id="cv" width="736" height="915" href="{img("cave.jpg")}"/><image id="sk" x="250" y="150" width="380" height="400" href="{img("sky.jpg")}"/><clipPath id="sp"><path d="{(SRC/"sky-path.txt").read_text()}"/></clipPath><clipPath id="cape"><path d="M330 632L352 620H398L426 630L438 655L450 690L456 725L470 770L486 805L520 832L556 846L470 850L440 862L395 862L340 864L300 850L262 850L284 815L300 760L308 700L320 650Z"/></clipPath><radialGradient id="fo"><stop stop-color="#9fb2d6" stop-opacity=".22"/><stop offset="1" stop-color="#9fb2d6" stop-opacity="0"/></radialGradient><radialGradient id="wa"><stop stop-color="#ffab5c" stop-opacity=".3"/><stop offset="1" stop-color="#ffab5c" stop-opacity="0"/></radialGradient><clipPath id="fr"><rect width="1000" height="1243" rx="22"/></clipPath></defs>'
    b+=f'<g clip-path="url(#fr)"><g transform="scale({k:.5f})"><use href="#cv"/><g clip-path="url(#sp)"><use class="c1" href="#sk"/><g class="c2o"><use class="c2" href="#sk"/></g><rect class="li" x="250" y="150" width="380" height="400" fill="#eaf1ff"/>{bats}</g>{s}{leds}<ellipse class="gw" cx="590" cy="610" rx="230" ry="150" fill="url(#wa)"/><ellipse class="gw" cx="225" cy="610" rx="150" ry="110" fill="url(#wa)" style="animation-delay:-2s"/><g class="cp"><use href="#cv" clip-path="url(#cape)"/></g><g class="fog"><ellipse cx="220" cy="850" rx="380" ry="60" fill="url(#fo)"/><ellipse cx="620" cy="880" rx="340" ry="52" fill="url(#fo)"/></g><g class="fog fog2"><ellipse cx="420" cy="500" rx="330" ry="46" fill="url(#fo)"/></g>{drips}{motes}</g></g>'
    svg('hero',1000,1243,b,css,'Pixel art: a caped figure in front of glowing monitors inside a cave, with clouds and bats outside.')


hero()
about(); stack(); projects(); analytics()
badge('c-github','GitHub','#000000','GitHub'); badge('c-repoverse','Repoverse live','#d9803a',None,'#160d05')
for n,t,c,f in [('t-ml','Machine Learning','#c2553a','#fff'),('t-sql','SQL','#3f5fa8','#fff'),('t-dsa','DSA','#ffb45e','#160d05'),('t-mobile','Mobile Apps','#000000','#fff')]: badge(n,t,c,None,f)
print({p.name:p.stat().st_size//1024 for p in sorted(OUT.glob('*.svg'))})
