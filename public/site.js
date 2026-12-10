const menu = document.querySelector('.menu-toggle');
// Keep links from the earlier single-page site useful after the move to dedicated pages.
const legacyAnchors = {about:'/about/',beliefs:'/our-commitments.html',work:'/resources/',metrics:'/resources/metrics-that-matter/','compelling-evidence':'/resources/compelling-evidence/',implementation:'/resources/implementation-maturity/',transparency:'/resources/beyond-the-dashboard/','quality-assurance':'/resources/evidence-quality-assurance/',resources:'/resources/',community:'/network/',connect:'/contact/'};
if (['/','/index.html','/public/index.html'].includes(location.pathname) && legacyAnchors[location.hash.slice(1)]) location.replace(legacyAnchors[location.hash.slice(1)]);
const nav = document.querySelector('#navigation');
function closeMenu() { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); }
menu.addEventListener('click', () => { const open = menu.getAttribute('aria-expanded') !== 'true'; nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', String(open)); });
const dropdowns = [...document.querySelectorAll('.nav-dropdown')];
dropdowns.forEach(item => item.addEventListener('toggle', () => { if (item.open) dropdowns.forEach(other => { if (other !== item) other.open = false; }); }));
document.addEventListener('click', event => { if (!event.target.closest('.nav-dropdown')) dropdowns.forEach(d => d.open = false); });
document.addEventListener('keydown', event => { if (event.key !== 'Escape') return; const open = dropdowns.find(d => d.open); if (open) { open.open = false; open.querySelector('summary').focus(); } else if (nav.classList.contains('open')) { closeMenu(); menu.focus(); } });
nav.querySelectorAll('a').forEach(a => a.addEventListener('click', closeMenu));
document.querySelectorAll('[data-print]').forEach(button => button.addEventListener('click', () => window.print()));

function downloadText(name, text) {
 const url = URL.createObjectURL(new Blob([text], { type:'text/plain;charset=utf-8' }));
 const link = document.createElement('a'); link.href = url; link.download = name; document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
document.querySelectorAll('[data-review]').forEach(form => {
 const fieldsets = [...form.querySelectorAll('fieldset')];
 const summary = form.querySelector('.review-summary');
 const status = form.querySelector('.tool-status');
 function update() {
  const counts = {}; let remaining = 0;
  fieldsets.forEach(field => { const checked = field.querySelector('input:checked'); if (checked) counts[checked.value] = (counts[checked.value] || 0) + 1; else remaining++; });
  summary.textContent = [...Object.entries(counts).map(([name, count]) => `${name}: ${count}`), `${remaining} of ${fieldsets.length} criteria remain unreviewed.`].join(' · ');
  status.textContent = '';
 }
 function findings() {
  return ['LEARNER SUCCESS NETWORK', form.dataset.review === 'readiness' ? 'District Readiness Profile' : 'Compelling Evidence Review', 'Draft 0.1 — preliminary self-reflection; no overall score', '', ...fieldsets.map(field => `${field.querySelector('legend').textContent}\nRating: ${field.querySelector('input:checked')?.value || 'Not reviewed'}\nEvidence / next step: ${field.querySelector('textarea').value || 'Not provided'}\n`), summary.textContent, '', 'Ratings require supporting evidence. Completion does not establish validity, evidence sufficiency, or validated readiness.'].join('\n');
 }
 form.addEventListener('change', update);
 form.addEventListener('submit', event => event.preventDefault());
 form.addEventListener('reset', () => setTimeout(update, 0));
 form.querySelector('[data-download-review]').addEventListener('click', () => { downloadText(`lsn-${form.dataset.review}-review.txt`, findings()); status.textContent = 'Findings downloaded to your device.'; });
 form.querySelector('[data-copy-review]').addEventListener('click', async () => { try { await navigator.clipboard.writeText(findings()); status.textContent = 'Findings copied.'; } catch { status.textContent = 'Clipboard access is unavailable. Use Download findings to keep your review.'; } });
});

const indicators = [
 ['Authentic Demonstrations of Learning','Learner Experiences','Leading indicator','Percentage of eligible learners completing a qualifying authentic performance assessment.','Define what qualifies as authentic, the eligible population, participation records, reporting period, and exclusions. Participation does not establish mastery.'],
 ['Meaningful Learner Agency','Learner Experiences','Leading indicator','Percentage of learners regularly making and explaining meaningful learning decisions.','Define meaningful decisions and frequency; combine appropriate learner reports and evidence of decisions. Examine whose experiences are missing.'],
 ['Access to Grade-Level Learning','Learner Experiences','Leading indicator','Percentage of learners receiving appropriately challenging, grade-level learning opportunities.','Specify grade-level expectations, evidence of opportunity, sampling, and accessibility. Access does not establish demonstrated learning.'],
 ['Evidence-Based Feedback','Learner Experiences','Leading indicator','Percentage of learners receiving and using actionable feedback during learning.','Define actionable feedback and evidence of learner use; document the eligible population and collection methods.'],
 ['Academic Growth','Learner Outcomes','Lagging indicator','Change in academic performance across an established measurement period.','Specify the assessment, scale, comparison period, eligible population, missing data, and appropriate uncertainty.'],
 ['Demonstrated Academic Mastery','Learner Performance','Lagging indicator','Percentage of assessed learners meeting defined academic mastery criteria.','Specify mastery criteria, assessment alignment, scoring procedures, and assessed population. Do not generalize beyond appropriate evidence.'],
 ['Postsecondary Transition','Learner Outcomes','Lagging indicator','Percentage of eligible graduates entering documented postsecondary pathways.','Specify qualifying pathways, the follow-up period, eligible graduates, verification sources, and missing follow-up data.'],
 ['Implementation of Shared Commitments','Implementation','Leading indicator','Extent to which identified practices are consistently implemented.','Specify the practice, observation or review criteria, scope, and consistency expectations. Adoption does not establish quality or impact.'],
 ['Implementation Readiness','Conditions and Capacity','Leading indicator','Evidence of organizational capacity to implement an identified educational commitment.','Examine clarity, capacity, planning, and ownership with supporting evidence; retain a multidimensional profile.']
];
const results = document.querySelector('#indicator-results');
if (results) {
 const search = document.querySelector('#indicator-search'), domain = document.querySelector('#indicator-domain'), type = document.querySelector('#indicator-type');
 function render() {
  const words = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const matching = indicators.filter(item => (!domain.value || item[1] === domain.value) && (!type.value || item[2] === type.value) && words.every(word => item.join(' ').toLowerCase().includes(word)));
  results.replaceChildren();
  matching.forEach(item => {
   const card = document.createElement('article'); card.className = 'indicator-card';
   const kind = document.createElement('p'); kind.className = 'indicator-kind'; kind.textContent = `${item[1]} · ${item[2]}`;
   const title = document.createElement('h3'); title.textContent = item[0];
   const desc = document.createElement('p'); desc.textContent = item[3];
   const details = document.createElement('details'); const label = document.createElement('summary'); label.textContent = 'Specification considerations'; const spec = document.createElement('p'); spec.textContent = item[4]; details.append(label, spec);
   const note = document.createElement('p'); note.className = 'caption'; note.textContent = `LSN-IND-${String(indicators.indexOf(item) + 1).padStart(3, '0')} · Draft 0.1 · Proposed; technical review required.`;
   card.append(kind, title, desc, details, note); results.append(card);
  });
  if (!matching.length) { const p = document.createElement('p'); p.className = 'no-results'; p.textContent = 'No indicators match these filters. Reset filters or try a broader term.'; results.append(p); }
  document.querySelector('#indicator-count').textContent = `${matching.length} ${matching.length === 1 ? 'indicator' : 'indicators'}`;
 }
 [search, domain, type].forEach(input => input.addEventListener('input', render));
 document.querySelector('#reset-indicators').addEventListener('click', () => { search.value = domain.value = type.value = ''; render(); search.focus(); });
 render();
}
const reach = document.querySelector('#reach');
if (reach) {
 const quality = document.querySelector('#quality'), mastery = document.querySelector('#mastery');
 function simulate() {
  document.querySelector('#reach-value').textContent = `${reach.value}%`;
  document.querySelector('#mastery-value').textContent = `${mastery.value}%`;
  document.querySelector('#simulation-result').textContent = `${reach.value}% of eligible learners received the opportunity. Experience quality is rated ${quality.value.toLowerCase()}. Among assessed learners, ${mastery.value}% met the defined mastery criteria. These are separate findings: broad participation does not establish experience quality, mastery for all eligible learners, or evidence of impact.`;
 }
 [reach, quality, mastery].forEach(input => input.addEventListener('input', simulate)); simulate();
}
const interest = document.querySelector('#interest-form');
if (interest) {
 function interestText() {
 const data = new FormData(interest);
 return ['LEARNER SUCCESS NETWORK', 'Founding District Partnership — expression of interest', 'Developing initiative; this is not a membership application.', '', ...['District','State or region','Contact name','Contact email','Implementation stage','Current approach'].map(key => `${key}: ${data.get(key)}`), `Areas of interest: ${data.getAll('Interests').join(', ') || 'Not specified'}`].join('\n');
 }
 const emailLink = document.querySelector('#interest-email');
 interest.addEventListener('input', () => { emailLink.hidden = true; });
 interest.addEventListener('submit', event => {
  event.preventDefault(); if (!interest.reportValidity()) return;
  emailLink.href = 'mailto:learnersuccessnetwork@outlook.com?subject='+encodeURIComponent('Founding District Partnership — '+new FormData(interest).get('District'))+'&body='+encodeURIComponent(interestText());
  emailLink.hidden = false;
  document.querySelector('#interest-status').textContent = 'Your draft is ready for learnersuccessnetwork@outlook.com. Open it in your email app, then review and send. Nothing has been sent yet. If you do not use a default email app, download the profile and email it as an attachment.';
 });
 interest.querySelector('[data-download-interest]').addEventListener('click', () => {
  if (!interest.reportValidity()) return;
  downloadText('lsn-expression-of-interest.txt', interestText()+'\n\nThis file was prepared locally. It has not been submitted to LSN.\nSend to learnersuccessnetwork@outlook.com when ready.');
  document.querySelector('#interest-status').textContent = 'Your expression of interest was downloaded. It has not been sent to LSN. Email it to learnersuccessnetwork@outlook.com when ready.';
 });
}

const searchDialog = document.querySelector('#site-search'), query = document.querySelector('#site-query'), searchResults = document.querySelector('#search-results');
let searchIndex, searchFailed = false;
function renderSearch() {
 const words = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
 searchResults.replaceChildren();
 if (!searchIndex) { document.querySelector('#search-count').textContent = searchFailed ? 'Search is unavailable. Explore the resource library or main navigation.' : 'Loading pages…'; return; }
 const matches = searchIndex.filter(page => words.every(word => `${page.title} ${page.text}`.toLowerCase().includes(word)));
 matches.forEach(page => { const li = document.createElement('li'), a = document.createElement('a'); a.href = page.url; a.textContent = page.title; li.append(a); searchResults.append(li); });
 document.querySelector('#search-count').textContent = matches.length ? `${matches.length} ${matches.length === 1 ? 'page' : 'pages'} found` : 'No pages match. Try evidence, readiness, or implementation.';
}
document.querySelector('#open-search').addEventListener('click', async () => {
 closeMenu(); query.value = ''; searchDialog.showModal(); query.focus(); renderSearch();
 if (!searchIndex) { try { const response = await fetch('/public/search-index.json'); if (!response.ok) throw new Error('Search index unavailable'); searchIndex = await response.json(); searchFailed = false; } catch { searchFailed = true; } renderSearch(); }
});
query.addEventListener('input', renderSearch);
searchDialog.querySelector('.dialog-close').addEventListener('click', () => searchDialog.close());
searchDialog.addEventListener('close', () => document.querySelector('#open-search').focus());
