const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#navigation');
function closeMenu() { navigation.classList.remove('open'); menuButton.setAttribute('aria-expanded', 'false'); }
menuButton.addEventListener('click', () => { const open = menuButton.getAttribute('aria-expanded') !== 'true'; menuButton.setAttribute('aria-expanded', String(open)); navigation.classList.toggle('open', open); });
navigation.querySelectorAll('a,button').forEach(item => item.addEventListener('click', closeMenu));
document.addEventListener('keydown', event => { if (event.key === 'Escape' && navigation.classList.contains('open') && !navigation.querySelector('details[open]')) { closeMenu(); menuButton.focus(); } });

const tabs = [...document.querySelectorAll('[role="tab"]')];
function activateTab(tab, focus = false) {
  tabs.forEach(item => { const selected = item === tab; item.setAttribute('aria-selected', String(selected)); item.tabIndex = selected ? 0 : -1; document.getElementById(item.getAttribute('aria-controls')).hidden = !selected; });
  if (focus) tab.focus();
}
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => activateTab(tab));
  tab.addEventListener('keydown', event => { let next; if (event.key === 'ArrowRight') next = (index + 1) % tabs.length; if (event.key === 'ArrowLeft') next = (index + tabs.length - 1) % tabs.length; if (event.key === 'Home') next = 0; if (event.key === 'End') next = tabs.length - 1; if (next !== undefined) { event.preventDefault(); activateTab(tabs[next], true); } });
});

const guides = {
  learning: { type: 'Conversation guide', title: 'See learning through the learner’s eyes.', intro: 'Use a short conversation to understand how learners experience school. Invite honest answers and listen before proposing a solution.', sections: [{title:'Invite a learner’s perspective',items:['When have you felt most interested in your learning? What made that experience different?','Where do you feel known, included, and able to contribute?','When can you make a meaningful choice about what or how you learn?','What is challenging you right now? What support would help?','How do you know you are growing? What work are you proud of?']},{title:'Look for patterns together',items:['Invite learners to identify what adults understood and what they missed.','Compare experiences across learners; preserve differences rather than reducing them to one average.','Avoid recording names or identifying details unless there is a clear need and appropriate consent.']},{title:'Choose a next step',items:['Name one learning condition you want to strengthen.','Agree on one change, who will support it, and when you will check back.','Ask learners what evidence would show that the change helped.']}], reflection:'What will learners experience differently because we listened?' },
  evidence: { type:'Planning guide', title:'Build a more meaningful picture of success.', intro:'Start with what your community values. Then decide which evidence will help you understand progress and choose a useful next action.', sections:[{title:'Define the learning you value',items:['Write one clear statement of what learners should know, be able to do, or experience.','Invite learners, families, and educators to explain what that statement means in practice.','Name the decision this evidence will inform.']},{title:'Bring evidence together',items:['Consider student work, performances, exhibitions, learner reflection, and classroom experience alongside existing measures.','Ask how the evidence will show growth, mastery, readiness, or agency.','Check whose experiences may be missing and whether the evidence is accessible, fair, and appropriate for the decision.']},{title:'Plan for use',items:['Identify who will review the evidence, how often, and with what context.','Discuss what the evidence can and cannot tell you.','Agree on a response and return later to examine its effect on learning.']}], reflection:'What decision can we make better because we have this evidence?' },
  design: {type:'Team discussion guide',title:'Move from a shared vision to a shared next step.',intro:'Use these questions to connect your community’s vision, accountability practices, and continuous improvement work.',sections:[{title:'Begin with a shared purpose',items:['Whose definition of learner success is reflected in our current system? Who else needs a voice?','What should our graduates know, be able to do, and be ready for?','Which strengths in our current approach should we build on?']},{title:'Look across the whole system',items:['Connect your vision and design to frameworks, evidence, implementation tools, professional learning, technology, and community engagement.','Identify one point where those parts support each other—and one where they work at cross-purposes.','Choose a manageable starting point that would improve the learner experience.']},{title:'Build a learning cycle',items:['Describe the change you will try and the reason you think it will help.','Name the people responsible, the support they need, and a review date.','Decide how learners and families will help interpret what changes.']}],reflection:'What is one coherent next step we can own together?'}
};
const resourceDialog = document.querySelector('#resource-dialog');
const connectDialog = document.querySelector('#connect-dialog');
let currentGuide;
let dialogOpener;
function openDialog(dialog, opener) { dialogOpener = opener; dialog.showModal(); document.body.classList.add('dialog-open'); }
function closeDialog(dialog) { dialog.close(); }
document.querySelectorAll('[data-resource]').forEach(button => button.addEventListener('click', () => {
  currentGuide = guides[button.dataset.resource];
  const content = document.querySelector('#dialog-content');
  content.replaceChildren();
  const label = document.createElement('p'); label.className = 'eyebrow'; label.textContent = currentGuide.type; content.append(label);
  const title = document.createElement('h2'); title.id = 'dialog-title'; title.textContent = currentGuide.title; content.append(title);
  const intro = document.createElement('p'); intro.textContent = currentGuide.intro; content.append(intro);
  currentGuide.sections.forEach(section => { const heading = document.createElement('h3'); heading.textContent = section.title; const list = document.createElement('ol'); section.items.forEach(text => { const item = document.createElement('li'); item.textContent = text; list.append(item); }); content.append(heading, list); });
  const reflection = document.createElement('p'); reflection.className = 'dialog-callout'; reflection.textContent = currentGuide.reflection; content.append(reflection);
  openDialog(resourceDialog, button);
}));
document.querySelector('#download-guide').addEventListener('click', () => {
  if (!currentGuide) return;
  const text = ['LEARNER SUCCESS NETWORK', 'Beyond the Dashboard.', '', currentGuide.title, '', currentGuide.intro, ...currentGuide.sections.flatMap(section => ['', section.title, ...section.items.map((item,index) => `${index + 1}. ${item}`)]), '', currentGuide.reflection, '', 'Starting guide developed from the Learner Success Network concept framework.'].join('\n');
  const url = URL.createObjectURL(new Blob([text], {type:'text/plain;charset=utf-8'}));
  const link = document.createElement('a'); link.href = url; link.download = `learner-success-${Object.keys(guides).find(key => guides[key] === currentGuide)}-guide.txt`; document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
});
document.querySelectorAll('[data-connect]').forEach(button => button.addEventListener('click', () => { openDialog(connectDialog, button); }));
document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelectorAll('.close-dialog').forEach(button => button.addEventListener('click', () => closeDialog(dialog)));
  dialog.addEventListener('click', event => { if (event.target === dialog) { const box = dialog.getBoundingClientRect(); if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) closeDialog(dialog); } });
  dialog.addEventListener('close', () => { document.body.classList.remove('dialog-open'); dialogOpener?.focus(); });
});
document.querySelector('#connect-resources').addEventListener('click', () => closeDialog(connectDialog));

document.querySelector('#connect-about').addEventListener('click', () => closeDialog(connectDialog));


// Header dropdowns, current updates, and search of existing homepage content.
const headerDropdowns = [...document.querySelectorAll('.header-dropdown')];
function closeHeaderDropdowns(except) { headerDropdowns.forEach(item => { if (item !== except) item.open = false; }); }
headerDropdowns.forEach(item => item.addEventListener('toggle', () => { if (item.open) closeHeaderDropdowns(item); }));
document.addEventListener('click', event => { if (!event.target.closest('.header-dropdown')) closeHeaderDropdowns(); });
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  const open = headerDropdowns.find(item => item.open);
  if (open) { event.preventDefault(); open.open = false; open.querySelector('summary').focus(); }
});
document.querySelectorAll('.header-dropdown-menu a,.header-dropdown-menu button').forEach(item => item.addEventListener('click', () => closeHeaderDropdowns()));
const headerSearchDialog = document.querySelector('#header-search-dialog');
const headerSearchInput = document.querySelector('#header-search-input');
const headerSearchResults = document.querySelector('#header-search-results');
const headerSearchStatus = document.querySelector('#header-search-status');
const headerSearchEntries = [
  {title:'About the Network',href:'#about',terms:'purpose accountability learning vision'},
  {title:'Five proposed priorities',href:'#work',terms:'strategic focus roadmap work'},
  ...[...document.querySelectorAll('.priority-card')].map(card=>({title:card.querySelector('h3').textContent,href:`#${card.id}`,terms:card.textContent})),
  {title:'Our Commitments',href:'our-commitments.html',terms:"THRIVING LEARNERS Champion the comprehensive development of every learner through academic mastery, continuous growth, readiness, and physical, social, and emotional well-being. LEARNER EMPOWERMENT Cultivate educational experiences that empower learners to exercise agency, amplify their voices, make meaningful choices, and take ownership of their learning and future. METRICS THAT MATTER Advance higher expectations and more meaningful measures that reflect the full scope of educational quality and learner success. COMPELLING EVIDENCE Champion authentic demonstrations of learning that make visible what learners know, what they can do, how they grow, and how they apply their knowledge and skills. PURPOSEFUL INNOVATION Catalyze research-informed educational innovation that expands meaningful learning opportunities, strengthens educational practices, and drives continuous improvement. COMMUNITY EMPOWERMENT Empower students, families, educators, and communities to collectively define, understand, and advance educational quality through shared expectations and transparent accountability. QUALITY ASSURANCE AND RECOGNITION Advance rigorous standards of educational quality and recognize educational organizations that demonstrate their commitment to learner success through credible evidence, meaningful accountability, and continuous improvement. COLLECTIVE ADVANCEMENT Cultivate a national network that advances educational quality and learner success through collaboration, open access to knowledge, shared expertise, and collective action."},
  {title:'Starting guides',href:'#resources',terms:'resources learner conversation evidence planning team discussion guide'},
  {title:'Our community',href:'#community',terms:'network educators researchers measurement experts families learners'},
  {title:'Connect with the Network',href:'#connect',terms:'membership join contact events'}
];
function renderHeaderSearch() {
  const words = headerSearchInput.value.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);
  const matches = headerSearchEntries.filter(entry=>words.every(word=>`${entry.title} ${entry.terms}`.toLocaleLowerCase().includes(word)));
  headerSearchResults.replaceChildren();
  matches.forEach(entry=>{const li=document.createElement('li');const link=document.createElement('a');link.href=entry.href;link.textContent=entry.title;link.addEventListener('click',()=>closeDialog(headerSearchDialog));li.append(link);headerSearchResults.append(li);});
  headerSearchStatus.textContent = matches.length ? `${matches.length} ${matches.length === 1 ? 'match' : 'matches'} on this homepage` : 'No matches on this homepage. Try a broader topic such as evidence or learning.';
}
document.querySelector('#header-search-button').addEventListener('click', event=>{headerSearchInput.value='';renderHeaderSearch();openDialog(headerSearchDialog,event.currentTarget);headerSearchInput.focus();});
headerSearchInput.addEventListener('input',renderHeaderSearch);
const headerNewsDialog=document.querySelector('#header-news-dialog');
document.querySelector('#header-news-button').addEventListener('click',event=>openDialog(headerNewsDialog,event.currentTarget));
document.querySelector('#header-news-priorities').addEventListener('click',()=>closeDialog(headerNewsDialog));

if (location.pathname.endsWith('our-commitments.html')) { headerSearchEntries.forEach(entry=>{if(entry.href.startsWith('#')) entry.href='index.html'+entry.href;}); }
