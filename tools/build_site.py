"""Build the public LSN pages from reviewed Markdown and shared components."""
from pathlib import Path
import re, html, json, ast

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'content'
PUBLIC = ROOT / 'public'
PAGES = [
 ('about','About LSN','Shared purpose. Meaningful accountability.','Understand the mission, vision, commitments, and purpose of the Learner Success Network.'),
 ('model','The Next-Generation Accountability Model','Common Standards. Local Ownership. Credible Evidence.','Explore the proposed national framework, 12 design standards, and five measurement domains.'),
 ('resources','National Accountability Resource Library','From Shared Expectations to Meaningful Action.','Find draft frameworks, practical reflection tools, and resources for next-generation accountability.'),
 ('resources/metrics-that-matter','Metrics That Matter','Measure What Matters. Understand What Matters. Improve What Matters.','Explore nine proposed educational indicators and the national indicator specification framework.'),
 ('resources/compelling-evidence','Compelling Evidence','Meaningful Claims Require Credible Evidence.','Connect educational claims to appropriate evidence and complete a preliminary evidence review.'),
 ('resources/implementation-maturity','Implementation and Maturity','Moving Beyond Adoption to Meaningful Implementation.','Distinguish readiness, implementation, reach, experience quality, performance, and evidence confidence.'),
 ('resources/beyond-the-dashboard','Beyond the Dashboard','Accountability Is More Than Reporting Results.','Build community understanding and ownership through transparent, meaningful public reporting.'),
 ('resources/evidence-quality-assurance','Evidence Quality Assurance','Strengthening the Credibility of Educational Claims.','Examine proposed standards for educational measurement, evidence quality, and responsible interpretation.'),
 ('network','The National Learner Success Network','Common Standards. Local Ownership. Collective Improvement.','Explore the developing national network and proposed Founding District Partnership.'),
 ('accountability-in-action','Accountability in Action','Moving from Frameworks to Meaningful Practice.','Examine the district case study framework and a proposed Fleming County practice example.'),
 ('research','Research and Technical Foundations','Meaningful Accountability Requires a Credible Foundation.','Find foundational references and distinguish research, proposed practice, and evidence of impact.'),
 ('get-started','Begin Your Next-Generation Accountability Journey','Begin with shared purpose. Build with evidence.','Use the implementation roadmap and a multidimensional district readiness reflection.'),
]
PILLARS = [
 ('Metrics That Matter','metrics-that-matter','Measure what meaningfully contributes to learner success.'),
 ('Compelling Evidence','compelling-evidence','Establish credible evidence of educational quality and learning.'),
 ('Implementation and Maturity','implementation-maturity','Examine how deeply and effectively commitments are implemented.'),
 ('Beyond the Dashboard','beyond-the-dashboard','Build community understanding, ownership, and continuous improvement.'),
 ('Evidence Quality Assurance','evidence-quality-assurance','Strengthen the credibility of measures, evidence, and educational claims.'),
]

def esc(s): return html.escape(str(s), quote=True)
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def inline(s):
 s = esc(s.replace('\\',''))
 s = re.sub(r'\[([^\]]+)\]\((https?://[^ )]+|mailto:[^ )]+|/[^ )]+)\)', lambda m:f'<a href="{m[2]}">{m[1]}</a>',s)
 s = re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
 s = re.sub(r'\*(.+?)\*',r'<em>\1</em>',s)
 return s

def diagram(title, items, note='Proposed framework. Relationships require examination through implementation and research.'):
 return '<figure class="diagram"><figcaption>'+esc(title)+'</figcaption><ol class="diagram-steps">'+''.join('<li><strong>'+esc(t)+'</strong><span>'+esc(d)+'</span></li>' for t,d in items)+'</ol><p class="caption">'+esc(note)+'</p></figure>'

def cards(items):
 return '<div class="cards">'+''.join(f'<a class="link-card" href="{u}"><h3>{esc(t)}</h3><p>{esc(d)}</p><span>Explore this topic <span aria-hidden="true">↗</span></span></a>' for t,u,d in items)+'</div>'

def review(kind, questions, options):
 labels = ''.join(f'<fieldset><legend>{i+1}. {esc(q)}</legend><div class="rating-options">'+''.join(f'<label><input type="radio" name="{kind}-{i}" value="{esc(o)}">{esc(o)}</label>' for o in options)+f'</div><label class="notes-label">Supporting evidence or next step<textarea name="note-{i}" rows="2"></textarea></label></fieldset>' for i,q in enumerate(questions))
 return f'<form class="review-tool" data-review="{kind}"><p class="tool-label">Preliminary self-reflection · no overall score</p>{labels}<p class="review-summary" role="status">{len(questions)} criteria remain unreviewed.</p><div class="tool-actions"><button type="button" class="button" data-download-review>Download findings</button><button type="button" class="button secondary" data-copy-review>Copy findings</button><button type="reset" class="text-button">Reset review</button></div><p class="tool-status" role="status"></p><p class="caption">Proposed planning instrument. Ratings require supporting evidence. Completion does not establish validity, evidence sufficiency, or a validated readiness score. Your responses stay in this tab and are not submitted to LSN.</p></form>'

EVIDENCE_QUESTIONS = ['The educational claim is precisely defined.','The evidence directly supports the claim.','The evidence reflects the appropriate reporting period.','The evidence is authentic and verifiable.','The evidence adequately represents the intended population or domain.','The evidence is sufficient for the intended conclusion.','Scoring and interpretation procedures are clearly established.','Limitations and alternative explanations are documented.']
READINESS = [('Shared vision and purpose','The district has a clearly defined, community-informed vision of learner success.'),('Community ownership','Stakeholders have meaningful opportunities to establish and examine shared expectations.'),('Meaningful indicators','The district can identify indicators aligned with its educational commitments.'),('Evidence quality','Evidence requirements and appropriate interpretation procedures are established.'),('Implementation capacity','Leadership, staffing, resources, and expertise support implementation.'),('Public transparency','The district communicates meaningful findings and limitations.'),('Continuous improvement','Evidence informs specific decisions and improvement actions.'),('Organizational sustainability','The district has structures supporting ongoing implementation and evaluation.')]
ROADMAP = [('Establish Shared Purpose','Engage the community and define learner success.'),('Examine Readiness','Evaluate organizational clarity, capacity, planning, and ownership.'),('Establish Commitments','Identify meaningful expectations for learners and educational quality.'),('Develop Metrics That Matter','Select and technically specify appropriate indicators.'),('Define Compelling Evidence','Establish evidence requirements and review procedures.'),('Implement and Monitor','Examine reach, quality, implementation maturity, and performance.'),('Communicate and Engage','Share findings and strengthen community understanding.'),('Continuously Improve','Use evidence to identify priorities and examine progress.')]
DOMAINS = [('Conditions and Capacity','Are the necessary conditions in place? Resources, leadership, shared understanding, organizational capacity, and readiness.'),('Implementation','Are intended practices being implemented? Consistency, depth, fidelity, adaptation, and implementation quality.'),('Learner Experiences','What are learners actually experiencing? Reach, access, rigor, relevance, engagement, agency, and opportunity.'),('Learner Performance','What can learners demonstrate? Knowledge, competencies, academic mastery, and application.'),('Learner Outcomes','What results are learners achieving over time? Growth, readiness, graduation, and sustained success.')]

def components():
 return {
 'pillars':cards([(t,'/resources/'+s+'/',d) for t,s,d in PILLARS]),
 'model':diagram('Five pillars. Learner success at the center.',[(t,d) for t,s,d in PILLARS],'Community ownership and continuous improvement connect all five pillars to learner success.'),
 'domains':diagram('Five measurement domains',DOMAINS,'Related constructs require distinct evidence. Implementation maturity is not experience quality, demonstrated mastery, or sustained success.'),
 'influence':diagram('A proposed theory of influence',[(t,d) for t,d in [('What We Value','Shared expectations for learner success.'),('What We Measure','Meaningful indicators aligned with those expectations.'),('What We Understand','Credible evidence of opportunities, experiences, quality, and outcomes.'),('What We Prioritize','Informed decisions about resources, practices, and improvement.'),('What Learners Experience','Meaningful changes in educational opportunities and practices.'),('What Learners Achieve','Growth, mastery, readiness, agency, and sustained success.')]]),
 'evidence-process':diagram('The evidence-centered accountability process',[('Establish the Claim','What do we want to conclude?'),('Identify Required Evidence','What would support that conclusion?'),('Collect Appropriate Evidence','How will the evidence be generated?'),('Examine Evidence Quality','Is the evidence relevant, credible, and sufficient?'),('Interpret the Evidence','What conclusions are supported?'),('Respond and Improve','What should change because of what we learned?')]),
 'maturity':diagram('The implementation pathway',[('Not Started','Implementation has not begun.'),('Emerging','Initial planning, capacity building, or limited implementation.'),('Building','Foundational practices and initial evidence.'),('Improving','More consistent, deeper, higher-quality practices.'),('Sustaining','High-quality implementation monitored and maintained over time.')],'Developmental pathway. Evidence, rather than elapsed time, determines progress. Maturity is separate from goal attainment.'),
 'dimensions':diagram('Four distinct accountability questions',[('Reach','Who is receiving the opportunity? Access, participation, coverage, and equity.'),('Quality','How meaningful is the experience? Depth, rigor, consistency, and authenticity.'),('Performance','What can learners demonstrate? Knowledge, mastery, competencies, and transfer.'),('Confidence','How credible is the evidence? Sufficiency, precision, and technical quality.')]),
 'community-cycle':diagram('The community accountability cycle',[('Define','Establish shared expectations with the community.'),('Measure','Identify meaningful indicators and evidence.'),('Understand','Examine findings and limitations together.'),('Respond','Agree on priorities and improvement actions.'),('Revisit','Examine progress and refine shared expectations.')],'Proposed cycle. Community ownership is an ongoing process, not a single engagement activity.'),
 'roadmap':diagram('District implementation roadmap',ROADMAP,'Adapt the sequence to local capacity, community priorities, and state requirements.'),
 'evidence-review':review('evidence',EVIDENCE_QUESTIONS,['Met','Partial','Not met']),
 'readiness':review('readiness',[t+': '+d for t,d in READINESS],['In place','Developing','Not yet in place']),
 'indicators':'''<div class="indicator-tool"><p class="tool-label">Proposed indicator library · 9 draft examples</p><div class="filter-grid"><label>Search indicators<input type="search" id="indicator-search" placeholder="Search a name or educational priority"></label><label>Measurement domain<select id="indicator-domain"><option value="">All domains</option>'''+''.join('<option>'+esc(d[0])+'</option>' for d in DOMAINS)+'''</select></label><label>Indicator type<select id="indicator-type"><option value="">All types</option><option>Leading indicator</option><option>Lagging indicator</option></select></label></div><div class="filter-status"><p id="indicator-count" role="status">9 indicators</p><button id="reset-indicators" class="text-button">Reset filters</button></div><div id="indicator-results" class="cards"></div><noscript><p>Enable JavaScript to filter the library. <a href="/public/downloads/indicator-library.txt">Download all nine proposed indicators</a>.</p></noscript><p class="caption">Proposed indicators. Technical specification and review are required. Additional filters will be added when grade bands, evidence sources, reporting frequencies, and technical review metadata are specified.</p></div>''',
 'simulator':'''<div class="simulator"><p class="tool-label">Illustrative reporting simulator · hypothetical values</p><h3>Authentic Demonstrations of Learning</h3><div class="filter-grid"><label for="reach">Learner experience reach <output id="reach-value" for="reach">75%</output><input id="reach" type="range" min="0" max="100" value="75"></label><label>Experience quality<select id="quality"><option>Emerging</option><option selected>Building</option><option>Improving</option><option>Sustaining</option></select></label><label for="mastery">Demonstrated mastery among assessed learners <output id="mastery-value" for="mastery">62%</output><input id="mastery" type="range" min="0" max="100" value="62"></label></div><p id="simulation-result" role="status"></p><p class="caption">Experience quality uses an illustrative local rating. It is separate from organizational maturity. No causal relationship, common denominator, or validated performance threshold is implied. Evidence confidence requires a separate review.</p></div>''',
 'report-tile':'''<article class="report-tile"><p class="tool-label">Illustrative data only · not actual district results</p><h3>Every Learner Experiences Authentic Learning</h3><p>Students regularly apply academic knowledge and competencies to meaningful, real-world challenges.</p><dl class="report-stats"><div><dt>Current reach</dt><dd>75%</dd></div><div><dt>Previous reach</dt><dd>60%</dd></div><div><dt>Change</dt><dd>+15 points</dd></div><div><dt>Experience quality</dt><dd>Building</dd></div><div><dt>Evidence confidence</dt><dd>Preliminary</dd></div></dl><p>Community commitment: 100% reach.</p><h4>What we learned</h4><p>More learners are receiving authentic learning opportunities. The quality and depth of those opportunities remain inconsistent.</p><h4>What happens next</h4><p>Expand access, strengthen assessment design, and establish more consistent evidence review procedures.</p></article>''',
 'interest-form':'''<div class="interest-panel"><h3>Express interest in the partnership</h3><p>The Founding District Partnership is under development. Use this form to prepare a district profile. It is not an application for membership or recognition.</p><form id="interest-form"><div class="filter-grid"><label>District name<input name="District" required autocomplete="organization"></label><label>State or region<input name="State or region" required autocomplete="address-level1"></label><label>Contact name<input name="Contact name" required autocomplete="name"></label><label>Contact email<input name="Contact email" type="email" required autocomplete="email"></label><label>Implementation stage<select name="Implementation stage"><option>Explore</option><option>Commit</option><option>Implement</option><option>Demonstrate</option><option>Advance</option></select></label></div><label>Current accountability approach<textarea name="Current approach" rows="3" required></textarea></label><fieldset><legend>Areas of interest</legend>'''+''.join('<label class="check-option"><input type="checkbox" name="Interests" value="'+esc(t)+'">'+esc(t)+'</label>' for t,s,d in PILLARS)+'''</fieldset><p class="caption">Provide professional contact details only. Do not include student records or sensitive information. Your entries remain in this tab unless you download or email them. Email drafts are addressed to learnersuccessnetwork@outlook.com; review and send in your email app.</p><div class="tool-actions"><button class="button" type="submit">Prepare email draft</button><button class="button secondary" type="button" data-download-interest>Download expression of interest</button></div><p id="interest-status" role="status">Prepare a draft, then review and send it in your email app. Nothing is submitted through this website.</p><a id="interest-email" class="button" hidden>Open email draft</a></form></div>''',
 }

def markdown(text):
 lines=text.strip().splitlines(); out=[]; toc=[]; i=0; comp=components(); used={}
 while i<len(lines):
  line=lines[i].strip()
  if not line: i+=1;continue
  if line.startswith('{{') and line.endswith('}}'):
   out.append(comp[line[2:-2]]);i+=1;continue
  m=re.match(r'^(#{1,6})\s+(.+)',line)
  if m:
   level=max(2,min(4,len(m[1]))); title=m[2].replace('**',''); ident=slug(title);used[ident]=used.get(ident,0)+1
   if used[ident]>1: ident+='-'+str(used[ident])
   out.append(f'<h{level} id="{ident}">{inline(title)}</h{level}>')
   if level==2:toc.append((ident,title))
   i+=1;continue
  if line.startswith('|'):
   rows=[]
   while i<len(lines) and lines[i].strip().startswith('|'):
    row=[c.strip() for c in lines[i].strip().strip('|').split('|')]
    if not all(re.fullmatch(r':?-+:?',c.replace(' ','')) for c in row):rows.append(row)
    i+=1
   out.append('<div class="table-scroll" tabindex="0" role="region" aria-label="'+esc(toc[-1][1] if toc else 'Reference table')+'"><table><thead><tr>'+''.join('<th scope="col">'+inline(c)+'</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(c)+'</td>' for c in row)+'</tr>' for row in rows[1:])+'</tbody></table></div>');continue
  if line.startswith('- ') or re.match(r'^\d+\. ',line):
   ordered=not line.startswith('- ');tag='ol' if ordered else 'ul';items=[]
   while i<len(lines) and (lines[i].strip().startswith('- ') or re.match(r'^\d+\. ',lines[i].strip())):
    items.append(re.sub(r'^(?:- |\d+\. )','',lines[i].strip()));i+=1
   out.append('<'+tag+'>'+''.join('<li>'+inline(s)+'</li>' for s in items)+'</'+tag+'>');continue
  paragraph=[line];i+=1
  while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||\{\{|- |\d+\. )',lines[i].strip()):paragraph.append(lines[i].strip());i+=1
  out.append('<p>'+inline(' '.join(paragraph))+'</p>')
 return '\n'.join(out),toc

def header(path):
 def link(url,title): return f'<a href="{url}"'+(' aria-current="page"' if path==url else '')+'>'+title+'</a>'
 def dropdown(title,links):return '<details class="nav-dropdown"><summary>'+title+'</summary><div>'+''.join(link(u,t) for u,t in links)+'</div></details>'
 return '<a class="skip" href="#main">Skip to content</a><div class="utility"><div class="wrap"><span>Every learner. Every community. Every future.</span><span>Advancing next-generation accountability</span></div></div><header class="header"><div class="wrap header-inner"><a class="brand" href="/" aria-label="Learner Success Network home"><img src="/public/assets/interwoven-network-logo.png" width="2172" height="724" alt="The Learner Success Network. Beyond the Dashboard."></a><button class="menu-toggle" aria-expanded="false" aria-controls="navigation">Menu <span aria-hidden="true">☰</span></button><nav id="navigation" aria-label="Main navigation">'+dropdown('About',[('/about/','About LSN'),('/our-commitments.html','Our Commitments'),('/transparency/','Organizational Transparency')])+link('/model/','The Model')+dropdown('Resources',[('/resources/','Resource Library')]+[('/resources/'+s+'/',t) for t,s,d in PILLARS]+[('/publications/','Publications'),('/glossary/','Glossary')])+dropdown('Network',[('/network/','The National Network'),('/accountability-in-action/','Accountability in Action'),('/contact/','Contact LSN')])+link('/research/','Research')+link('/get-started/','Get Started')+'<button class="search-button" aria-label="Search the website" id="open-search"><svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="6.5"/><path d="m15 15 6 6"/></svg></button></nav></div></header>'

def footer():
 return '<footer><div class="wrap"><div class="footer-grid"><div><a class="brand" href="/"><img src="/public/assets/interwoven-network-logo.png" width="2172" height="724" loading="lazy" alt="The Learner Success Network. Beyond the Dashboard."></a><p>Meaningful measures. Credible evidence.<br>Better learning.</p></div><nav aria-label="Explore LSN"><a href="/about/">About LSN</a><a href="/model/">The Model</a><a href="/resources/">Resource Library</a><a href="/network/">The National Network</a></nav><nav aria-label="More information"><a href="/research/">Research and Technical Foundations</a><a href="/transparency/">Organizational Transparency</a><a href="/contact/">Contact LSN</a><a href="/accessibility-privacy/">Accessibility and Privacy</a></nav></div><div class="footer-bottom"><span>© 2026 Learner Success Network</span><span>Changing Accountability. Advancing Learner Success.</span></div></div></footer><dialog id="site-search" aria-labelledby="search-title"><button class="dialog-close" aria-label="Close search">✕</button><h2 id="search-title">Explore the Network</h2><label for="site-query">Search pages, frameworks, and tools</label><input id="site-query" type="search" placeholder="Try evidence or readiness" autocomplete="off"><p id="search-count" role="status"></p><ul id="search-results"></ul></dialog>'

SEARCH=[]
def page(path,title,subtitle,desc,body,home=False,raw=False):
 rendered,toc=(body,[]) if raw else markdown(body)
 url='/' if not path else '/'+path+'/'
 if path=='our-commitments':url='/our-commitments.html'
 SEARCH.append({'title':title,'url':url,'text':desc+' '+re.sub('<[^>]+>',' ',rendered)})
 if home:main=rendered
 else:
  crumb='<a href="/">Home</a> <span aria-hidden="true">/</span> '+('<a href="/resources/">Resources</a> <span aria-hidden="true">/</span> ' if path.startswith('resources/') else '')+'<span>'+esc(title)+'</span>'
  aside='<aside class="page-sidebar"><nav aria-label="On this page"><p class="eyebrow">On this page</p>'+''.join('<a href="#'+i+'">'+esc(t)+'</a>' for i,t in toc)+'</nav><a class="sidebar-link" href="/get-started/">Plan your next step</a></aside>'
  main='<div class="page-heading"><div class="wrap"><nav class="breadcrumbs" aria-label="Breadcrumb">'+crumb+'</nav><p class="eyebrow">Learner Success Network · Working edition</p><h1>'+esc(title)+'</h1><p class="page-subtitle">'+esc(subtitle)+'</p></div></div><div class="wrap page-layout">'+aside+'<article class="page-content">'+rendered+'<div class="publication-meta"><strong>Development status</strong><p>Draft 0.1 · Published December 10, 2026 · Working edition for local discussion, planning, and review. Frameworks and planning tools are proposed; expert review, field testing, and technical validation are not established.</p><p>Resource ID: LSN-'+esc(path.upper().replace('/','-'))+' · <a href="/research/">Research foundations</a> · <a href="/transparency/">Review and permissions information</a></p><button class="text-button" type="button" data-print>Print or save this page as PDF</button></div></article></div>'
 doc='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#062b4d"><title>'+esc(title)+' | Learner Success Network</title><meta name="description" content="'+esc(desc)+'"><link rel="canonical" href="https://www.learnersuccess.org'+url+'"><meta property="og:title" content="'+esc(title)+'"><meta property="og:description" content="'+esc(desc)+'"><meta property="og:type" content="website"><link rel="icon" href="/public/assets/network-icon-32.png" sizes="32x32"><link rel="stylesheet" href="/public/site.css"><script src="/public/site.js" defer></script></head><body>'+header(url)+'<main id="main">'+main+'</main>'+footer()+'</body></html>\n'
 targets=[ROOT/'index.html',PUBLIC/'index.html'] if home else ([ROOT/'our-commitments.html',PUBLIC/'our-commitments.html'] if path=='our-commitments' else [ROOT/path/'index.html',PUBLIC/path/'index.html'])
 for p in targets:p.parent.mkdir(parents=True,exist_ok=True);p.write_text(doc)

def build():
 SEARCH.clear()
 indicator_rows=ast.literal_eval(re.search(r'const indicators = (\[.*?\n\]);',(PUBLIC/'site.js').read_text(),re.S)[1])
 (PUBLIC/'downloads'/'indicator-library.txt').write_text('LEARNER SUCCESS NETWORK\nProposed indicator library — draft 0.1\nPublished December 10, 2026. Technical specification and review required.\nIntended use: local discussion and planning; not a validated measurement instrument.\nNo specific open-content license has been designated.\n\n'+'\n\n'.join(f'LSN-IND-{i+1:03d}: {r[0]}\nDomain: {r[1]}\nType: {r[2]}\nDefinition: {r[3]}\nSpecification considerations: {r[4]}' for i,r in enumerate(indicator_rows))+'\n\nFull specification framework: https://www.learnersuccess.org/resources/indicator-specification/\nResearch foundations: https://www.learnersuccess.org/research/\n')
 for p,t,sub,desc in PAGES:page(p,t,sub,desc,(CONTENT/(p.replace('/','--')+'.md')).read_text())
 for p in sorted(CONTENT.glob('extra--*.json')):
  data=json.loads(p.read_text());page(**data)
 home=(CONTENT/'home.html').read_text();page('','Measure What Matters. Improve What Matters Most.','', 'Advancing next-generation accountability through meaningful indicators, credible evidence, community ownership, and continuous improvement.',home,home=True,raw=True)
 (PUBLIC/'search-index.json').write_text(json.dumps(SEARCH,ensure_ascii=False))
 urls=['https://www.learnersuccess.org'+s['url'] for s in SEARCH]
 sitemap='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+esc(u)+'</loc></url>' for u in urls)+'</urlset>'
 for base in [ROOT,PUBLIC]:
  (base/'sitemap.xml').write_text(sitemap);(base/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://www.learnersuccess.org/sitemap.xml\n')
 print(f'Built {len(SEARCH)} pages and shared navigation, search index, and sitemap.')

if __name__=='__main__':build()
