import os,json,urllib.request,datetime,random,math,html,base64
from pathlib import Path
P=Path(__file__).parent; A=P/'assets'; A.mkdir(exist_ok=True)
red='#ed1427'; muted='#9d777e'; white='#f3e6e8'; bg='#0d0508'; random.seed(42)
def esc(s): return html.escape(str(s))
def text(x,y,s,size=15,color=white,bold=False): return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{esc(s)}</text>'
def rect(x,y,w,h,c,r=2,extra=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>'
def cell(x,y,w,c,i): return rect(x,y,w,w,c,1,f'class="pixel" style="animation-delay:{(i%41)*.035:.3f}s"')
def save(n,h,b):
 (A/(n+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {h}" width="880" height="{h}"><style>text{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}}.pixel{{animation:appear .45s both}}.line{{animation:appear .6s both}}@keyframes appear{{from{{opacity:0}}to{{opacity:1}}}}@media(prefers-reduced-motion:reduce){{.pixel,.line{{animation:none}}}}</style>{rect(0,0,880,h,bg,14)}{b}</svg>')
def head(s,cmd=''): return rect(30,29,12,12,red)+text(53,40,s,19,white,True)+text(65+len(s)*12,40,cmd,14,muted)
font={'M':['10001','11011','10101','10101','10001','10001','10001'],'O':['01110','10001','10001','10001','10001','10001','01110'],'H':['10001','10001','10001','11111','10001','10001','10001'],'S':['01111','10000','10000','01110','00001','00001','11110'],'I':['111','010','010','010','010','010','111'],'N':['10001','11001','11001','10101','10011','10011','10001']}
b=''; portrait=(A/'portrait.png').read_bytes(); b+=f'<image x="29" y="20" width="250" height="250" href="data:image/png;base64,{base64.b64encode(portrait).decode()}"/>'; x=318
for letter in 'MOHSIN':
 for yy,row in enumerate(font[letter]):
  for xx,v in enumerate(row):
   if v=='1': b+=cell(x+xx*15,48+yy*15,13,random.choice(['#e60018','#f00019','#b90016']),xx+yy*7+int(x))
 x+=(len(font[letter][0])+1)*15
b+=text(318,184,'Aspiring Software Engineer & Web Developer',17,white,True)+text(318,207,'Building software, designing visuals and exploring AI.',13)+rect(318,224,9,9,red)+text(337,233,'Sahiwal, Pakistan',14,muted); save('hero',295,b)
rows=[('HEAD → main','Building Jarvis — a local AI assistant','now'),('apextunes','ApexTunes — Android music player','project'),('gestiq','GestIQ — browser-based gesture control','project'),('design','Graphic design · Photoshop, Illustrator, Canva','skills'),('learning','C, C++, OOP · learning Python','ongoing'),('init','Software engineering student, Pakistan','profile')]; b=head('about','git log --graph')+rect(42,80,2,185,red)
for i,(tag,msg,when) in enumerate(rows):
 y=85+i*36;b+=cell(36,y-11,13,red,i)+text(70,y,tag,14,red if i==0 else muted)+text(235,y,msg,14,white,True)+text(800,y,when,12,muted)
save('about',307,b)
skills=[('JS','JavaScript','#f7df1e'),('5','HTML','#e34f26'),('3','CSS','#a260ed'),('C','C','#799bd5'),('C++','C++','#6295cb'),('Py','Python','#5a9ac9'),('DB','Databases','#65bc82'),('AI','AI tools','#f1c4cc'),('Ps','Photoshop','#31a8ff'),('Ai','Illustrator','#ff9a00'),('Ca','Canva','#35c8d0'),('Git','Git','#f05032')]; b=head('stack','ls ~/stack | wc -l  12')
for i,(ico,name,c) in enumerate(skills):
 x=34+(i%6)*136;y=63+(i//6)*85;b+=rect(x,y,126,76,'#190a0f',10)+text(x+43,y+33,ico,25,c,True)+text(x+10,y+59,name,13,white,True)
save('stack',245,b)
# Public snapshot from recording; live values replace it when workflow succeeds.
vals=[251,0,1,16,5]; langs={'Other':87,'JavaScript':7,'HTML':5,'CSS':1}; total=258; days=[]; live=False
try:
 token=os.environ.get('PROFILE_TOKEN');
 if token:
  q='query { user(login:"mohsinapex") { repositories(first:100,ownerAffiliations:OWNER,isFork:false) { totalCount nodes { stargazerCount languages(first:10) { edges { size node { name } } } } } contributionsCollection { totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'
  req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':q}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'profile-refresh'}); u=json.load(urllib.request.urlopen(req))['data']['user']; cc=u['contributionsCollection']; rr=u['repositories']; vals=[cc['totalCommitContributions'],cc['totalPullRequestContributions'],cc['totalIssueContributions'],sum(r['stargazerCount'] for r in rr['nodes']),rr['totalCount']]; total=cc['contributionCalendar']['totalContributions']; days=[w['contributionDays'] for w in cc['contributionCalendar']['weeks']]; l={}
  for r in rr['nodes']:
   for e in r['languages']['edges']:
    n=e['node']['name']; n='Other' if n not in ['JavaScript','HTML','CSS','Python','C','C++','Shell'] else n; l[n]=l.get(n,0)+e['size']
  langs={k:round(v/sum(l.values())*100) for k,v in sorted(l.items(),key=lambda x:-x[1])[:5]};live=True
except Exception as e: print('Live refresh unavailable:',e)
b=head('stats','log scale')+rect(490,29,12,12,red)+text(513,40,'languages',19,white,True)
for i,(n,v) in enumerate(zip(['commits','PRs','issues','stars','repos'],vals)):
 x=42+i*86; h=0 if not v else max(9,int(math.log1p(v)/math.log1p(max(vals+[1]))*125)); b+=text(x,190-h-12,v,17,white,True)+text(x,211,n,12,muted)
 for j in range(0,h,7): b+=cell(x,188-j,5,red,i+j)+rect(x+7,188-j,45,5,'#c80019',1,f'class="pixel" style="animation-delay:{j*.009}s"')
colors=['#e5001b','#ff5966','#ff9b9e','#f9e4e5','#9a1727']; grid=[]
for i,(n,v) in enumerate(langs.items()): grid += [colors[i]]*v; b+=rect(694,72+i*24,10,10,colors[i])+text(711,82+i*24,n,12)+text(825,82+i*24,str(v)+'%',12,muted)
for i,c in enumerate(grid[:100]): b+=cell(490+(i%10)*18,65+(i//10)*15,13,c,i)
b+=text(30,239,'GitHub live data' if live else 'Recorded snapshot · refresh workflow enabled',11,muted);save('stats',257,b)
b=head('streak','contribution graph')+text(705,53,total,24,red,True)+text(705,71,'in the last year',12,muted)
for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']): b+=text(48+i*53,75,m,10,muted)
for w in range(53):
 for d in range(7):
  v=days[w][d]['contributionCount'] if w<len(days) and d<len(days[w]) else 0
  c=['#210b12','#62091b','#a50920','#e30b28','#ff7783'][min(v,4)]; b+=cell(47+w*12,88+d*12,10,c,w+d)
for i,s in enumerate(['Mon','Wed','Fri']): b+=text(10,107+i*24,s,9,muted)
b+=text(705,115,'Live calendar' if live else 'Awaiting sync',13,white,True)+text(705,137,'GitHub activity',12,muted); save('streak',190,b)
projects=[('ApexTunes','Ad-free Android music player','Android · Material You'),('Apex-Route','Switch speaker and earpiece audio','Android · Audio routing'),('apextunes.fm','Web companion to ApexTunes','HTML · Music player'),('GestIQ','Hand tracking and air drawing','JavaScript · MediaPipe')]; b=head('projects','gh repo list')
for i,(n,d,t) in enumerate(projects):
 x=25+i%2*420;y=60+i//2*112;b+=rect(x,y,405,100,'#190a0f',9)+text(x+16,y+26,'▣ '+n,17,red,True)+text(x+16,y+52,d,13)+text(x+16,y+78,t,12,muted)
 for j in range(4): b+=cell(x+350+j*10,y+19,7,colors[j],j)
save('projects',293,b)
quotes=['Build what you wish existed.','Small steps compound into big results.','Stay curious. Keep creating.','Make it work, then make it better.']; q=quotes[datetime.date.today().toordinal()%len(quotes)];save('footer',105,head('git push origin main')+text(30,68,q,15)+text(30,89,'Writing objects: 100%, done.',12,muted))
