"""grsajib.dev: writes the finished page into the repo folder."""
import base64,hashlib,html,json,os,re,shutil,sys,glob
sys.path.insert(0,'/home/claude/manga'); from conf import SCENES
R='/home/claude/golam-robbanie-sajib.github.io/' if len(sys.argv)<2 else sys.argv[1]; V='m1'; A=f'assets/{V}/'; S='/home/claude/web/src/'
E=html.escape; MAIL='mailto:me@grsajib.dev'; GH='https://github.com/Golam-Robbanie-Sajib'; LI='https://www.linkedin.com/in/golam-robbanie-sajib'
MARK='<svg viewBox="0 0 96 96" aria-hidden="true"><rect width="96" height="96" rx="22" fill="#1F3FFF"/><rect x="20" y="36" width="11" height="24" fill="#fff"/><rect x="35" y="20" width="11" height="56" fill="#fff"/><rect x="50" y="30" width="11" height="36" fill="#fff"/><rect x="65" y="42.5" width="11" height="11" fill="#00C8F0"/></svg>'
IC=dict(out='<path d="M6 14 14 6M7.5 6H14v6.5"/>',down='<path d="M10 4v11M5.5 10.5 10 15l4.5-4.5"/>',file='<path d="M10 3v10M6 9.5l4 4 4-4M4 17h12"/>')
def ic(n): return f'<svg class="ic" viewBox="0 0 20 20" aria-hidden="true">{IC[n]}</svg>'
def a(t,h,c='lk',i=None): x=h.startswith('http'); return f'<a class="{c}" href="{h}"{" rel=noopener" if x else ""}>{t}{ic(i or "out") if (x or i) else ""}</a>'
def art(n,alt,lazy=True,extra=''):
    b=f'{A}base-{n}'; pic=lambda src,cls: f'<picture><source media="(max-width:719px)" {"data-" if src else ""}srcset="{b}-p.webp"><img class="base" {"data-" if src else ""}src="{b}-d.webp" alt="{E(alt)}"{"" if src else cls}></picture>'
    q=lambda f: f'{f[0]*100:g}% {f[1]*100:g}%'; c=SCENES[n]; return f'<div class="art" data-wake="{n}" style="--fd:{q(c["focus"])};--fp:{q(c.get("tall",c["focus"]))}"{extra}>'+(pic(True,'')+f'<noscript>{pic(False,"")}</noscript>' if lazy else pic(False,' fetchpriority="high"'))+'</div>'
def pane(n,alt,pts,cls='',inner='',mpts=None):
    P=lambda p: ','.join(f'{x}% {y}%' for x,y in p); Q=lambda p: ' '.join(f'{x},{y}' for x,y in p); m=mpts or pts
    return f'<figure class="panel {cls}" data-scene><div class="pane" style="--c:polygon({P(pts)});--cm:polygon({P(m)})">{art(n,alt)}<svg class="edge e-l" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="{Q(pts)}"/></svg><svg class="edge e-s" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="{Q(m)}"/></svg></div>{inner}</figure>'
def nar(t,cls,at=0): return f'<p class="nar {cls}"{f" data-at={at}" if at else ""}>{t}</p>'
BP='<svg viewBox="0 0 200 124" preserveAspectRatio="none" aria-hidden="true"><path d="M100 4C160 4 196 24 196 53 196 82 160 101 108 102 101 102 95 102 89 101.500 83 111 70 118.500 52 120 61 113 66 106 67 98.500 27 93 4 76 4 53 4 24 40 4 100 4Z"/></svg>'
BF=BP.replace('viewBox','class="flip" viewBox')
def bub(t,cls='',at=0,flip=False): return f'<p class="bub {cls}"{f" data-at={at}" if at else ""}>{BF if flip else BP}<span>{t}</span></p>'
SHOUT='<svg viewBox="0 0 200 120" preserveAspectRatio="none" aria-hidden="true"><path d="M6 62 24 46 10 24 44 31 54 5 78 25 104 3 118 26 152 7 153 32 190 25 177 50 197 67 170 76 182 104 146 92 131 117 108 95 78 115 68 92 32 105 40 80Z"/></svg>'
def case(id_,h,facts,prob,part,links='',note='',cls=''):
    f=''.join(f'<li>{x}</li>' for x in facts)
    return f'''<article class="case {cls}" id="{id_}"><h2 class="ink">{h}</h2><div class="cols"><div><h3>The problem</h3><p>{prob}</p></div><div><h3>My part</h3><p>{part}</p></div><div class="facts"><ul role="list">{f}</ul>{f'<p class="note">{note}</p>' if note else ''}{f'<div class="lks">{links}</div>' if links else ''}</div></div></article>'''
def sfx(t,cls,at=.5): return f'<span class="sfx {cls}" lang="bn" aria-hidden="true" data-at={at}>{t}</span>'

cover=f'''<section class="cover" id="top" data-scene data-mode="load"><div class="frame">{art('cover','Manga drawing of Sajib in glasses, headphones and a three-colour hoodie on a Chattogram rooftop at night. Hanger, a small round robot, floats beside him.',False)}</div>
<div class="shard"><svg class="sh e-l" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,10 84,0 100,100 0,100"/></svg><svg class="sh e-s" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,0 100,6 100,100 0,100"/></svg>
<h1><span>Signals in.</span> <span>Systems out.</span></h1><p class="lead">I’m Golam Robbanie Sajib, an AI engineer. I build LLM agents and the backends behind them, fine-tune speech models, and ship the apps people reach them through.</p><div class="acts"><a class="btn pri" href="{MAIL}">Email me</a><a class="btn" href="#work">See the work</a></div><p class="fine">Open to remote roles and contract builds. Chattogram, GMT+6.</p></div>
{nar('Scroll, and the ink wakes up. '+ic('down'),'cue')}</section>'''

night=f'''<section class="sheet first">{pane('night','His room at night, seen from behind. He types at two screens while rain falls on the city outside the barred window.',[(0,0),(100,0),(100,93),(0,100)],'wide',nar('Chattogram, past midnight. The whole city is talking.','tl')+nar('No machine understands a word of it.','br',.55)+sfx('ঝমঝম','rain',.45)+sfx('খট খট','keys',.62),[(0,0),(100,0),(100,96),(0,100)])}</section>'''

voice=f'''<section class="pin" id="work" data-scene data-mode="pin" aria-label="Scene: interrupting the machine"><div class="stage"><div class="side a"><img data-src="{A}s-ear.webp" alt=""></div><div class="side b"><img data-src="{A}s-bars.webp" alt=""></div><div class="cut">{art('voice','Close-up. Hanger is in the middle of a sentence. Sajib turns with one hand at his headphone and interrupts.')}</div><div class="rim"></div>
{bub('Sure, I can book that for Tuesday at','b1',0,True)}<p class="bub shout b2">{SHOUT}<span>Wait.<br>Thursday.</span></p>{bub('Thursday it is.','b3',0,True)}</div></section>
<section class="sheet">{case('voice-agent','A voice agent you can interrupt mid-sentence',['Public project','Real-time agents','FastAPI, Pipecat, Gemini Live, RTVI over WebSocket, Protobuf'],'Most voice assistants transcribe speech, send the text to a model, then synthesise a reply. Every hop adds delay, and the pause makes a conversation feel broken.','I built the backend that streams audio straight to and from the model over a WebSocket, with no transcription or synthesis step in between. It stops when you talk over it and calls tools, so a person can open, fill and submit a form by voice.',a('Try the live demo','https://ullva-nine.vercel.app/')+a('Read the code',GH+'/ULLVA-Ultra-Low-Latency-Voice-Agent-'),'The demo’s server sleeps when nobody is using it, so the first connection can take a minute.')}
<figure class="demo"><div class="win"><div class="tabs"><i></i><i></i><i></i><span>ullva-nine.vercel.app</span></div><img loading="lazy" decoding="async" src="assets/img/work/ullva.jpg" width="1600" height="1000" alt="The voice agent demo: a Connect button and a list of things to say, beside a form with name and email fields."></div><img class="peek" loading="lazy" decoding="async" src="{A}hanger-talk.webp" width="600" height="525" alt="">{bub('Go on. Interrupt me.','pk',0,True)}<figcaption>The demo’s new design. The live version still has its earlier look.</figcaption></figure></section>'''

inside=f'''<section class="pin" data-scene data-mode="pin" aria-label="Scene: inside the sound"><div class="stage"><div class="cut">{art('inside','Sajib and Hanger stand inside a sound wave. Hills built from thousands of glowing blocks rise around them.')}</div><div class="rim"></div>{nar('Inside the sound, every word has a shape.','in1',.30)}{nar('Teach a model one language too hard, and the others begin to fade.','in2',.58)}</div></section>
<section class="sheet">{case('speech-model','Teaching a multilingual speech model better Arabic without losing its English',['Under NDA','Model fine-tuning','Arabic and English in, text out'],'Fine-tune a model hard on one language and it starts to forget the others. The product needed both.','I built the data and training pipeline: converting and cleaning hundreds of hours of Arabic speech, mixing in English so the model keeps it, and training in short rounds that are evaluated before more GPU time is spent.','','I can explain the method and how it was evaluated on a call.')}</section>'''

teach=f'''<section class="sheet split">{pane('teach','Sajib sits on the floor facing Hanger. Cards with Bangla letters float in the air between them.',[(0,0),(100,0),(91,100),(0,100)],'s7',nar('Some words have no agreed spelling. Someone has to teach them.','bl',.5),[(0,0),(100,0),(100,95),(0,100)])}
<article class="case side-c" id="dialects"><h2 class="ink">Speech recognition for Bangla dialects that have no standard spelling</h2><h3>The problem</h3><p>Models trained on standard Bangla stumble on regional speech such as Chittagonian and Sylheti. There is little recorded data, and no agreed way to write the words down.</p><h3>My part</h3><p>My thesis trains a small adapter for each dialect on top of one shared multilingual model, with a gate that picks the right adapter from the audio itself. The experiments run on free-tier GPUs and are repeated to check that they hold.</p><p class="note">MS thesis, University of Chittagong. A journal paper is in progress, and results follow its publication.</p></article></section>'''

lab=lambda t,x,y,i: f'<span class="tagp" data-pin="{x},{y}" style="--i:{i}">{t}</span>'
ship=f'''<section class="bleed">{pane('ship','Sajib holds four glowing cables. Each runs to a different screen, and a Hanger leans out of every one.',[(0,5),(100,0),(100,95),(0,100)],'full',nar('One machine, many doors.','tl')+lab('Browser extension',.095,.445,0)+lab('Android app',.125,.985,1)+lab('Windows app',.90,.40,2)+lab('Web app',.875,.935,3),[(0,3),(100,0),(100,97),(0,100)])}</section>
<section class="sheet">{case('platforms','One AI product, shipped on four platforms',['Under NDA','In production','One API behind every client'],'Hours of recorded speech in Arabic and English had to become structured output people could act on, from whichever device they work on.','I worked across the product: the backend pipeline, sign-in, calendar integration, a retrieval agent that answers questions from past recordings, audio clean-up before recognition, scheduled jobs and webhooks. Then the clients against the same API: an Android app, a Windows desktop app and a browser extension.','','I can walk you through the architecture on a call.')}</section>'''

ALSO=[('Long recordings to transcripts and summaries','Hour-long Bangla and English audio or video, split into overlapping chunks so nothing is cut off, then summarised. Built on the open BanglaASR model.',a('Read the code',GH+'/STTS')),
('A goal planner that runs on the edge','Turns a goal written in plain language into a plan and syncs it to Google Calendar. Co-developed, on Cloudflare. Opens with a Google sign-in.',a('Open the live app','https://cloudflare-planner-app.pages.dev/')+a('Read the code',GH+'/cloudflare-planner-app')),
('Assessments that are hard to answer with AI','A hiring assessment platform that scores answers on five dimensions and reads typing and paste patterns to spot AI-assisted answers.','<span>Private. Ask me for a walkthrough.</span>'),
('A learning site with Python in the browser','My own study platform: tutorials and practice problems with a Python runtime, a line-by-line step tracer and spaced review, all client-side.','<span>Private. Ask me for a walkthrough.</span>'),
('A bin that sorts its own waste','An Arduino build that tells metal and wet waste apart with sensors and routes each with servos.',a('Read the code',GH+'/waste_management_IOT')),
('An air-quality monitor','An Arduino build that reads gas concentration, temperature and humidity and shows them on a display.',a('Read the code',GH+'/AIR_QUALITY_IOT'))]
also='<section class="sheet also" aria-labelledby="also-t"><h2 class="ink" id="also-t">Side stories</h2><p class="sub">Smaller things I have built, most of them open to read.</p><ul role="list">'+''.join(f'<li><h3>{t}</h3><p>{d}</p><div class="lks">{l}</div></li>' for t,d,l in ALSO)+'</ul></section>'

CAPS=[('Put an LLM behind an API you can trust','Backends in Python with FastAPI or in Node.js with TypeScript, PostgreSQL, async pipelines, OAuth and token sign-in, webhooks, scheduled jobs, and a fallback when a model provider goes down.','Open to read: the voice agent’s backend.'),
('Build agents that retrieve, use tools and show their sources','Retrieval over a team’s own documents and recordings, tool calling, answers that cite where each claim came from, and a person’s approval where the stakes need it.','Shown in the sign-off platform and the retrieval agent.'),
('Ship the app, not only the model','Android with Kotlin and Jetpack Compose, a Windows desktop client, a browser extension, and web front ends in React and Next.js.','Open to read: the voice agent’s web front end.'),
('Make a model better at your language','Fine-tuning speech models, parameter-efficient adapters, data pipelines for hundreds of hours of audio, language-model decoding, and evaluation by character and word error rate.','From my MS thesis research on Bangla dialects.'),
('Build voice agents that answer in real time','Streaming audio in both directions, interruption handling, tool calling, and the latency budget that makes a conversation feel natural.','Shown in the voice agent demo.'),
('Take AI off the server','Converting models from ONNX to TFLite so they run on Android, preprocessing on the phone, and sensor hardware on microcontrollers when the problem is physical.','From my model work on Android and the Arduino builds.')]
tech=f'''<section class="bleed" id="capabilities">{pane('tech','An action splash. Sajib throws his open palm at the reader while speed lines burst behind him and Hanger jumps in surprise.',[(0,0),(100,5),(100,100),(0,95)],'full tall',sfx('ধাম!','bam',.54),[(0,0),(100,3),(100,100),(0,97)])}<div class="over"><h2 class="ink">What you can hand me</h2><p>Six jobs I have done end to end. Take one on its own, or several together.</p></div></section>
<section class="sheet caps"><ul role="list">'''+''.join(f'<li><h3>{t}</h3><p>{d}</p><p class="note">{n}</p></li>' for t,d,n in CAPS)+'</ul></section>'

stamp=f'''<section class="sheet split rev" id="sign-off">{pane('approve','Sajib stands over a desk and brings a stamp down on a page. Hanger looks up at him and waits.',[(9,0),(100,0),(100,100),(0,100)],'s7',bub('Ready to send?','ask',.18,True)+sfx('ঠক!','thok',.56),[(0,0),(100,0),(100,95),(0,100)])}
<article class="case side-c"><h2 class="ink">LLM research and drafting that a person signs off before anything is sent</h2><h3>The problem</h3><p>A team wanted model-written research and messages they could trust: every claim traceable to a source, each customer’s data kept apart, and nothing leaving without approval.</p><h3>My part</h3><p>I worked on the multi-tenant backend, retrieval with citations, the approval workflow, and output in both English and Arabic.</p><p class="note">Under NDA, built for a regulated market. More on a call.</p>
<div class="draft" data-state="wait"><p class="dh"><strong>Hanger’s draft</strong><span>(an example)</span></p><p class="dt">Your parcel left the warehouse this morning and arrives on Thursday. <b>Source: shipping log, line 12</b></p><div class="dr"><button class="btn pri" type="button" id="approve">Approve it</button><p class="ds" role="status">Waiting for a person. Nothing has been sent.</p></div><svg class="seal" viewBox="0 0 200 80" aria-hidden="true"><path d="M6 8 194 4 196 74 4 77Z"/><path d="M14 15 187 11.500 188.500 67 12 69.500Z"/><text x="100" y="52" text-anchor="middle">APPROVED</text></svg></div></article></section>'''

WAYS=[('Join your team','A remote AI engineer inside a product team. I work from GMT+6, which covers the Gulf workday and European mornings.','For companies hiring full-time.'),('Build a scoped project','A voice agent, a speech model tuned to your language, or an LLM backend, delivered against a written design, with tests.','For teams with a defined outcome.'),('Audit or prototype','A short sprint to measure how your speech or LLM pipeline performs on your own data, or to prove an idea before you staff it.','For teams still deciding.')]
HOW=[('Design before code.','Every system starts as a short design document: the components, the data flow, the decisions and what each one trades away.'),('Tests are part of the delivery.','A service is not handed over without the tests that prove it works.'),('Honest numbers.','Baselines, failures and what was not measured are written down next to the results.')]
ways='<section class="sheet ways" id="together"><h2 class="ink">Three ways to work together</h2><p class="sub">Start small or start full-time. Either way you deal with me directly.</p><div class="strip">'+''.join(f'<div class="w w{i+1}"><h3>{t}</h3><p>{d}</p><p class="for">{f}</p></div>' for i,(t,d,f) in enumerate(WAYS))+'</div><div class="how">'+''.join(f'<p><strong>{t}</strong> {d}</p>' for t,d in HOW)+'</div></section>'

dawn=f'''<section class="pin" data-scene data-mode="pin" aria-label="Scene: dawn"><div class="stage"><div class="cut">{art('dawn','Sajib and Hanger sit on the roof edge, seen from behind, as the sun rises over the city and the port cranes.')}</div><div class="rim"></div>{nar('The same city. The same noise.','da1',.30)}<div class="title" data-at=.62><h2>Now it understands.</h2></div></div></section>'''
PATH=[('2025 to now','AI Engineer, ESAP AI','Riyadh, working remotely'),('2025 to 2026','MS, Electrical and Electronic Engineering','University of Chittagong'),('2020 to 2025','BSc, Electrical and Electronic Engineering','University of Chittagong'),('2023 to 2026','IEEE Student Branch, Webmaster then General Secretary','University of Chittagong')]
about=f'''<section class="sheet about" id="about"><div class="who"><div class="ph"><img loading="lazy" decoding="async" src="assets/img/sajib.jpg" width="PW" height="PH" alt="Golam Robbanie Sajib"></div><div><h2 class="ink">The person behind the drawing</h2><p>I’m Golam Robbanie Sajib. I trained as an electrical engineer at the University of Chittagong, where my MS thesis is on speech recognition for Bangla dialects. Since 2025 I have worked remotely as an AI engineer for ESAP AI, a startup in Riyadh.</p><p>That training covered signal processing, wireless communications and security, so I am as comfortable below the API as above it. I like the whole path: the signal, the model, the backend, and the app someone finally opens.</p><div class="lks">{a('Download my résumé (PDF)','resume.pdf','lk','file')}{a('GitHub',GH)}{a('LinkedIn',LI)}</div></div></div><dl>'''+''.join(f'<div><dt>{y}</dt><dd><strong>{t}</strong><span>{p}</span></dd></div>' for y,t,p in PATH)+'</dl></section>'

contact=f'''<section class="cover last" id="contact" data-scene data-mode="pass"><div class="frame">{art('morning','The same room in morning light. The chair is empty and turned toward the reader. Hanger waves from the desk.')}</div>{bub('Your turn.','wv',.55)}
<div class="shard"><svg class="sh e-l" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,10 84,0 100,100 0,100"/></svg><svg class="sh e-s" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,0 100,6 100,100 0,100"/></svg><h2>The next chapter needs you.</h2><p class="lead">Have a model, a dataset or a deadline? Tell me what you are building and where it is stuck. I will tell you plainly whether I can help.</p><div class="acts"><a class="btn pri" href="{MAIL}">Email me</a><button class="btn" type="button" id="copy" data-copy="me@grsajib.dev">Copy my address</button></div><p class="fine"><a href="{MAIL}">me@grsajib.dev</a></p></div></section>'''
NAV=[('Work','#work'),('Skills','#capabilities'),('Hire me','#together'),('About','#about'),('Résumé','resume.pdf')]
links=''.join(f'<a href="{h}">{t}</a>' for t,h in NAV)
body=f'''<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="bar"><a class="brand" href="#top" aria-label="grsajib, back to the top">{MARK}<span>grsajib</span></a><nav aria-label="Main">{links}</nav><div class="tools"><button class="mo" type="button" aria-pressed="false" aria-label="Pause motion" title="Pause motion"><svg viewBox="0 0 20 20" aria-hidden="true"><path class="pa" d="M7 5v10M13 5v10"/><path class="pl" d="M7 4.500v11l9-5.500z"/></svg></button><a class="btn pri mini" href="{MAIL}">Email me</a><button class="mn" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu"><i></i><i></i></button></div></div><i class="prog" aria-hidden="true"></i></header>
<div class="menu" id="menu" hidden><nav aria-label="Menu">{links}<a href="#contact">Contact</a></nav></div>
<main id="main">
{cover}
{night}
{voice}
{inside}
{teach}
{ship}
{also}
{tech}
{stamp}
{ways}
{dawn}
{about}
{contact}
</main>
<footer><p>© 2027 Golam Robbanie Sajib. Every scene was drawn for this site. Set in GRS Signal, a typeface made for it, and Atkinson Hyperlegible Next.</p><nav aria-label="Elsewhere">{a('GitHub',GH)}{a('LinkedIn',LI)}{a('Résumé (PDF)','resume.pdf','lk','file')}</nav></footer>'''

from PIL import Image
pw,ph=Image.open(R+'assets/img/sajib.jpg').size; body=body.replace('width="PW" height="PH"',f'width="{pw}" height="{ph}"'); uw,uh=Image.open(R+'assets/img/work/ullva.jpg').size; body=body.replace('width="1600" height="1000"',f'width="{uw}" height="{uh}"')
old=open(R+'index.html').read() if not os.path.exists(S+'ld.json') else ''
if old: open(S+'ld.json','w').write(re.search(r'<script type="application/ld\+json">(.*?)</script>',old,re.S).group(1))
LD=open(S+'ld.json').read()
HEAD_JS=f"var d=document.documentElement;d.className='js';window.WAKE_V=Math.min(innerWidth||9999,screen.width)<720?'p':'d';window.WAKE_DIR='{A}';window.WAKE_PRE={{}};if(window.Worker&&window.fetch&&!matchMedia('(prefers-reduced-data:reduce)').matches)['c','i','t','g'].forEach(function(k){{var f=WAKE_V+'-cover-a'+k+'.avif';WAKE_PRE[f]=fetch(WAKE_DIR+f,{{priority:'high'}});WAKE_PRE[f].catch(function(){{}})}});['map-'+WAKE_V+'.js','wake.js','page.js'].forEach(function(s){{var e=document.createElement('script');e.src=WAKE_DIR+s;e.async=false;document.head.appendChild(e)}});"
H64=base64.b64encode(hashlib.sha256(HEAD_JS.encode()).digest()).decode()
T='Golam Robbanie Sajib | AI engineer'; DESC='AI engineer in Chattogram, Bangladesh. I build LLM agents and their backends, fine-tune speech models, and ship the apps people use them through.'
def page(title,desc,bd,js=True,extra='',cls=''):
    csp=f"default-src 'none'; script-src 'self' 'sha256-{H64}'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; worker-src 'self'; manifest-src 'self'; base-uri 'self'; form-action 'none'"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<title>{title}</title>
<meta name="description" content="{desc}">
{extra}<meta name="theme-color" content="#FBFCFF">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/GRSSignal-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/atkinson-hyperlegible-next-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
{f'<script>{HEAD_JS}</script>' if js else ''}
<link rel="stylesheet" href="/{A}site.css">
</head>
<body{cls}>
{bd}
</body>
</html>
'''
OG=f'''<link rel="canonical" href="https://grsajib.dev/">
<meta name="author" content="Golam Robbanie Sajib">
<meta property="og:type" content="website">
<meta property="og:site_name" content="grsajib.dev">
<meta property="og:title" content="{T}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="https://grsajib.dev/">
<meta property="og:image" content="https://grsajib.dev/{A}og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Signals in. Systems out. Drawn in anime style: Sajib and his robot Hanger on a rooftop at night.">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" as="image" href="/{A}base-cover-d.webp" media="(min-width:720px)" fetchpriority="high">
<link rel="preload" as="image" href="/{A}base-cover-p.webp" media="(max-width:719px)" fetchpriority="high">
<script type="application/ld+json">{LD}</script>
'''
open(R+'index.html','w').write(page(T,DESC,body,True,OG))
nf=f'''<header class="top"><div class="bar"><a class="brand" href="/" aria-label="grsajib, home">{MARK}<span>grsajib</span></a></div></header><main class="lost"><img src="/{A}hanger-sleep.webp" width="600" height="525" alt="Hanger, asleep."><h1>This page was never drawn.</h1><p>The link is old or has a typo. The story starts on the home page.</p><div class="acts"><a class="btn pri" href="/">Go to the home page</a><a class="btn" href="{MAIL}">Email me</a></div></main>'''
open(R+'404.html','w').write(page('Page not found | grsajib.dev','This page does not exist.',nf,False,'<meta name="robots" content="noindex">\n'))
os.makedirs(R+A,exist_ok=True)
for f in ('wake.js','decode.js','site.css'): shutil.copy(S+f,R+A+f)
cfg={n:dict(src=s['src'],focus=s['focus'],tall=s.get('tall'),ca=s['ca'],**{k:s[k] for k in ('over','rain','rainAfter','motes') if k in s},layers=s['layers']) for n,s in SCENES.items()}
ln=open('/home/claude/web/package/dist/lenis.min.js').read(); ln=re.sub(r'//# sourceMappingURL.*','',ln)
open(R+A+'page.js','w').write('/* Lenis 1.3.32, MIT licence, https://github.com/darkroomengineering/lenis */\n'+ln.strip()+'\n'+open(S+'page.js').read().replace('/*SCENES*/{}',json.dumps(cfg,separators=(',',':'))))
shutil.copy('/home/claude/web/package/LICENSE',R+A+'lenis-LICENSE.txt')
print('built',len(body))
