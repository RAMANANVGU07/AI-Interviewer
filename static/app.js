const app=document.getElementById('app');
const configuredBasePath=document.querySelector('meta[name="app-base-path"]')?.content||'';
const appBasePath=configuredBasePath||(
 window.location.pathname==='/backend'||window.location.pathname.startsWith('/backend/')
  ?'/backend':''
);
const appPath=(path)=>`${appBasePath}${path}`;
let state={step:0,candidate:null,resume:null,profile:null,ats:null,sessionId:null,question:null,progress:null,submitting:false,video:null};
const escapeHtml=(value='')=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":"&#39;"}[c]));
function shell(content){app.innerHTML=`<div class="shell">${content}</div>`}
function stepper(n){return `<div class="stepper">${[1,2,3,4].map(i=>`<div class="step ${i<=n?'done':''}"></div>`).join('')}</div>`}

const accessMode=document.getElementById('accessMode');
const logoutButton=document.getElementById('logoutButton');
async function loadAccessMode(){
 try{
  const response=await fetch(appPath('/api/auth/me'),{credentials:'same-origin'});
  const data=await response.json();
  if(!response.ok)throw Error(data.detail||'Could not verify session');
  accessMode.textContent=data.demo?'Demo Mode':'Account Mode';
  logoutButton.textContent=data.demo?'Exit Demo':'Log out';
 }catch(error){
  accessMode.textContent='Session status unavailable';
  accessMode.title=error.message;
 }
}
loadAccessMode();
logoutButton.addEventListener('click',async()=>{
 logoutButton.disabled=true;
 try{
  const response=await fetch(appPath('/api/auth/logout'),{method:'POST',credentials:'same-origin'});
  if(!response.ok)throw Error('Could not end the session. Please try again.');
  window.location.assign(appPath('/'));
 }catch(error){
  accessMode.textContent=error.message;
  logoutButton.disabled=false;
 }
});

function landing(){
 shell(`<section class="hero"><div><div class="eyebrow">Resume-aware interview practice</div><h1>Build confidence for your next interview.</h1><p>Upload your resume, choose a target role, and practise with questions tailored to your experience.</p><div class="button-row"><button class="primary" id="start">Start interview</button></div></div><div class="hero-card"><strong>How it works</strong><ol><li>Tell us about your target role</li><li>Upload and review your resume</li><li>Answer personalised interview questions</li><li>Receive an evidence-based scorecard</li></ol><p class="muted" style="font-size:13px">This is an AI practice estimate, not a hiring decision.</p></div></section>`);
 document.getElementById('start').onclick=details;
}
function details(){
 state.step=1;
 shell(`<div style="max-width:720px;margin:auto">${stepper(1)}<div class="card"><div class="eyebrow">Step 1 of 4</div><h1>Candidate details</h1><form id="detailsForm"><div class="grid"><div class="field"><label for="name">Candidate name</label><input id="name" required maxlength="100" autocomplete="name"></div><div class="field"><label for="role">Target job role</label><input id="role" required maxlength="150" placeholder="e.g. Data Analyst"></div></div><div id="detailsError"></div><div class="button-row"><button class="secondary" type="button" id="back">Back</button><button class="primary" type="submit">Continue</button></div></form></div></div>`);
 document.getElementById('back').onclick=landing;
 document.getElementById('detailsForm').onsubmit=async e=>{
  e.preventDefault();const button=e.target.querySelector('[type="submit"]');button.disabled=true;
  try{const r=await fetch(appPath('/api/candidates'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:document.getElementById('name').value.trim(),target_role:document.getElementById('role').value.trim()})});const d=await r.json();if(!r.ok)throw Error(d.detail||'Could not save candidate details');state.candidate=d;resumeUpload()}catch(err){document.getElementById('detailsError').innerHTML=`<div class="error">${escapeHtml(err.message)}</div>`;button.disabled=false}
 };
}
function resumeUpload(){
 state.step=2;
 shell(`<div style="max-width:720px;margin:auto">${stepper(2)}<div class="card"><div class="eyebrow">Step 2 of 4</div><h1>Upload your resume</h1><p class="muted">PDF only, up to ${MAX_SIZE} MB.</p><form id="resumeForm"><div class="dropzone"><strong>Choose a PDF resume</strong><br><input type="file" id="resumeFile" accept=".pdf,application/pdf" required></div><div id="resumeStatus" style="margin-top:14px"></div><div class="button-row"><button class="secondary" type="button" id="back">Back</button><button class="primary" type="submit">Analyse resume</button></div></form></div></div>`);
 document.getElementById('back').onclick=details;
 document.getElementById('resumeForm').onsubmit=async e=>{
  e.preventDefault();const file=document.getElementById('resumeFile').files[0];if(!file)return;
  const button=e.target.querySelector('[type="submit"]');button.disabled=true;document.getElementById('resumeStatus').innerHTML='<div class="notice"><span class="spinner"></span>Extracting and analysing your resume...</div>';
  const fd=new FormData();fd.append('candidate_id',state.candidate.candidate_id);fd.append('role',state.candidate.target_role);fd.append('file',file);
  try{const r=await fetch(appPath('/api/resumes/analyze'),{method:'POST',body:fd});const body=await r.text();let d;try{d=body?JSON.parse(body):{}}catch{throw Error('The server could not process the resume right now. Please try again; if it continues, check the app terminal for details.')}if(!r.ok)throw Error(d.detail||'Resume analysis failed');state.resume=d.resume_id;state.profile=d.profile;state.ats=d.ats_assessment;profileReview()}catch(err){document.getElementById('resumeStatus').innerHTML=`<div class="error">${escapeHtml(err.message)}</div>`;button.disabled=false}
 };
}
const MAX_SIZE=5;
function profileReview(){
 state.step=3;const p=state.profile;
 const item=(title,values)=>`<div class="profile-item"><strong>${title}</strong><div class="chips">${(Array.isArray(values)?values:['']).filter(Boolean).map(v=>`<span class="chip">${escapeHtml(v)}</span>`).join('')||'<span class="muted">Not identified</span>'}</div></div>`;
 const ats=state.ats;
 const atsBreakdown=ats.breakdown.map(part=>`<div class="ats-factor"><div class="ats-factor-heading"><span>${escapeHtml(part.label)}</span><strong>${part.score}<span> / ${part.max_score}</span></strong></div><div class="ats-factor-track"><i style="width:${Math.round(part.score/part.max_score*100)}%"></i></div></div>`).join('');
 const atsImprovements=ats.improvements.length?ats.improvements.map(text=>`<li>${escapeHtml(text)}</li>`).join(''):'<li>No major gaps were detected in these checks. Tailor your final resume to each job posting.</li>';
 shell(`<div style="max-width:860px;margin:auto">${stepper(3)}<div class="card"><div class="eyebrow">Step 3 of 4</div><h1>Review your resume profile</h1><p class="muted">${escapeHtml(p.summary||'Resume information extracted.')}</p><section class="ats-card" aria-labelledby="atsTitle"><div class="ats-overview"><div><div class="eyebrow">Resume match estimate</div><h2 id="atsTitle">ATS score</h2><p class="muted">Estimated match for <strong>${escapeHtml(state.candidate.target_role)}</strong></p></div><div class="ats-score" style="--ats-score:${ats.score}%"><div><strong>${ats.score}</strong><span>/100</span></div></div></div><div class="ats-breakdown">${atsBreakdown}</div><div class="ats-improvements"><h3>Areas to improve</h3><ul>${atsImprovements}</ul></div><p class="ats-disclaimer">${escapeHtml(ats.disclaimer)}</p></section><div class="profile-grid">${item('Skills',p.skills)}${item('Education',p.education)}${item('Projects',p.projects)}${item('Experience',p.experience)}${item('Tools',p.tools)}${item('Clarification points',p.clarification_points)}</div><div class="button-row"><button class="secondary" id="back">Back</button><button class="primary" id="continue">Confirm and continue</button></div></div></div>`);
 document.getElementById('back').onclick=resumeUpload;document.getElementById('continue').onclick=setup;
}
function setup(){
 state.step=4;
 shell(`<div style="max-width:820px;margin:auto">${stepper(4)}<div class="card"><div class="eyebrow">Step 4 of 4</div><h1>Set up your interview</h1><form id="setupForm"><div class="mode-grid"><label class="mode selected" id="textMode"><input type="radio" name="mode" value="text" checked> <strong>Text interview</strong><p class="muted">Answer with written responses.</p></label><label class="mode" id="videoMode"><input type="radio" name="mode" value="video"> <strong>Video interview</strong><p class="muted">Talk with a Beyond Presence avatar. Camera and microphone permission are needed.</p></label></div><div class="notice" style="margin-top:16px">In video mode, Beyond Presence processes the avatar conversation and transcript. The transcript is returned to this app for answer feedback. Choose text mode if you do not want to use the video provider.</div><div class="grid" style="margin-top:18px"><div class="field"><label for="count">Interview length</label><select id="count"><option value="5">5 questions</option><option value="8">8 questions</option><option value="10">10 questions</option></select></div><div class="field"><label for="categories">Focus</label><select id="categories"><option value="mixed">Mixed</option><option value="behavioural">Behavioural</option><option value="technical">Technical</option><option value="project">Projects</option></select></div></div><div id="setupError"></div><div class="button-row"><button class="secondary" type="button" id="back">Back</button><button class="primary" type="submit">Start interview</button></div></form></div></div>`);
 document.querySelectorAll('.mode').forEach(label=>label.onclick=()=>{document.querySelectorAll('.mode').forEach(x=>x.classList.remove('selected'));label.classList.add('selected')});
 document.getElementById('back').onclick=profileReview;
 document.getElementById('setupForm').onsubmit=async e=>{
  e.preventDefault();const button=e.target.querySelector('[type="submit"]');button.disabled=true;
  const mode=document.querySelector('[name="mode"]:checked').value;
  const selected=document.getElementById('categories').value;
  try{const r=await fetch(appPath('/api/interviews'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({candidate_id:state.candidate.candidate_id,resume_id:state.resume,mode,question_count:Number(document.getElementById('count').value),categories:selected==='mixed'?[]:[selected]})});const d=await r.json();if(!r.ok)throw Error(d.detail||'Could not create interview');state.sessionId=d.session_id;state.video=d.video||null;startInterview(mode)}catch(err){document.getElementById('setupError').innerHTML=`<div class="error">${escapeHtml(err.message)}</div>`;button.disabled=false}
 };
}
async function startInterview(mode){
 const r=await fetch(appPath(`/api/interviews/${state.sessionId}/start`),{method:'POST'});const d=await r.json();
 if(!r.ok){shell(`<div class="card" style="max-width:600px;margin:60px auto"><div class="error">${escapeHtml(d.detail||'Could not start interview')}</div><button class="primary" style="margin-top:14px" onclick="setup()">Back to setup</button></div>`);return}
 state.question=d.question;state.progress=d.progress;
 if(mode==='video'){state.video=state.video||{url:d.video_url};renderVideoInterview();return}
 await showPriyaTyping();
 renderInterview();
}
function renderVideoInterview(message=''){
 shell(`<div style="max-width:1120px;margin:0 auto"><div class="card"><div class="status"><i class="status-dot" aria-hidden="true"></i> Beyond Presence video interview</div><h1>Interview with your AI avatar</h1><p class="muted">Allow camera and microphone access when your browser asks. The avatar will ask your planned questions. When the call is finished, use the button below to retrieve the transcript and prepare your scorecard. You can <a href="${escapeHtml(state.video.url)}" target="_blank" rel="noopener noreferrer">open the avatar in a separate browser tab</a> if permissions do not work in the embedded player.</p>${message?`<div id="videoStatus" class="notice">${escapeHtml(message)}</div>`:`<div id="videoStatus"></div>`}<div class="avatar-frame"><iframe title="Beyond Presence AI interviewer" src="${escapeHtml(state.video.url)}" allow="camera; microphone; fullscreen" allowfullscreen></div><div class="button-row"><button class="secondary" id="videoBack">End app session</button><button class="primary" id="finishVideo">Call finished — generate my report</button></div></div></div>`);
 document.getElementById('videoBack').onclick=endInterview;
 document.getElementById('finishVideo').onclick=finishVideoInterview;
}
async function finishVideoInterview(){
 const button=document.getElementById('finishVideo');button.disabled=true;
 document.getElementById('videoStatus').innerHTML='<div class="notice"><span class="spinner"></span>Retrieving the avatar transcript and evaluating answers...</div>';
 try{const r=await fetch(appPath(`/api/interviews/${state.sessionId}/finish-video`),{method:'POST'});const d=await r.json();if(!r.ok)throw Error(d.detail||'Could not complete the video interview');results(d.result)}
 catch(err){document.getElementById('videoStatus').innerHTML=`<div class="error">${escapeHtml(err.message)}</div>`;button.disabled=false}
}
function renderInterview(){
 const progress=state.progress.answered/state.progress.total*100;
 shell(`<div class="interview-layout"><section class="card question-card" aria-label="Interview with Priya">
  <div class="conversation-heading">
   <div class="priya-identity">${priyaAvatar()}<div class="priya-identity-copy"><strong>Priya</strong><span>AI Interviewer</span></div></div>
   <div class="conversation-progress"><span class="status"><i class="status-dot" aria-hidden="true"></i><span id="status">Your turn</span></span><div class="question-number" id="questionNumber">Question ${state.progress.answered+1} of ${state.progress.total}</div><div class="conversation-progress-track" aria-label="Interview progress"><div class="progress-fill" style="width:${progress}%"></div></div></div>
  </div>
  <div class="assistant-message"><span class="assistant-message-label">Priya · AI Interviewer</span><h1 class="question" id="questionText">${escapeHtml(state.question.question)}</h1></div>
  <form id="answerForm"><div class="field"><label for="answer">Your answer</label><textarea class="answer" id="answer" maxlength="5000" required placeholder="Structure your answer with context, actions, and results..."></textarea></div><div id="answerStatus"></div><div class="button-row"><button class="secondary" type="button" id="end">End interview</button><button class="primary" type="submit" id="submitAnswer">Submit answer</button></div></form>
 </section></div>`);
 document.getElementById('end').onclick=endInterview;
 document.getElementById('answerForm').onsubmit=submitAnswer;
}
function priyaAvatar(){
 return `<span class="priya-avatar" role="img" aria-label="Priya profile avatar"><img src="${appPath('/static/priya-avatar.svg')}" alt=""></span>`;
}
function renderPriyaTyping(){
 shell(`<section class="card typing-shell" aria-label="Interview with Priya"><div class="priya-identity">${priyaAvatar()}<div class="priya-identity-copy"><strong>Priya</strong><span>AI Interviewer</span></div></div><div class="typing-card" aria-live="polite" aria-busy="true"><div class="typing-copy"><strong>Preparing your next question</strong><div class="typing-indicator"><span>Priya is typing...</span><span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span></div></div></div></section>`);
}
async function showPriyaTyping(){
 renderPriyaTyping();
 await new Promise(resolve=>setTimeout(resolve,1400));
}
async function submitAnswer(e){
 e.preventDefault();if(state.submitting)return;state.submitting=true;
 const button=document.getElementById('submitAnswer');button.disabled=true;document.getElementById('answer').disabled=true;
 document.getElementById('status').textContent='Evaluating answer';document.getElementById('answerStatus').innerHTML='<div class="loading"><span class="spinner"></span>Evaluating your response...</div>';
 try{const r=await fetch(appPath(`/api/interviews/${state.sessionId}/answers`),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question_id:state.question.id,answer:document.getElementById('answer').value.trim(),mode:'text'})});const d=await r.json();if(!r.ok)throw Error(d.detail||'Could not submit your answer');
 if(d.status==='complete'){results(d.result)}else{state.question=d.next_question;state.progress=d.progress;await showPriyaTyping();renderInterview()}
 }catch(err){document.getElementById('answerStatus').innerHTML=`<div class="error">${escapeHtml(err.message)}</div>`;document.getElementById('answer').disabled=false;button.disabled=false}finally{state.submitting=false}
}
async function endInterview(){
 if(!confirm('End this interview now?'))return;
 const r=await fetch(appPath(`/api/interviews/${state.sessionId}/end`),{method:'POST'});const d=await r.json();if(r.ok)results(d.result);else shell(`<div class="error">${escapeHtml(d.detail||'Could not end interview')}</div>`);
}
function results(r){
 const score=r.overall_score??0;const category=Object.entries(r.category_scores||{});
 shell(`<div style="max-width:980px;margin:auto"><div class="card"><div class="score-head"><div class="eyebrow">Interview results</div><h1>${r.incomplete?'Incomplete practice report':'Practice scorecard'}</h1><div class="score-ring" style="--score:${score}%"><span>${r.overall_score==null?'—':score}</span></div><p class="muted">${escapeHtml(r.disclaimer||'AI-generated practice estimate; not a hiring decision.')}</p></div><div class="category-grid">${category.map(([k,v])=>`<div class="category"><span class="muted">${escapeHtml(k.replaceAll('_',' '))}</span><br><strong>${v}</strong><span class="muted"> /100</span></div>`).join('')}</div><div class="result-grid" style="margin-top:22px"><div><h3>Strengths</h3><ul>${(r.strengths||[]).map(x=>`<li>${escapeHtml(x)}</li>`).join('')||'<li>Complete more answers for detailed strengths.</li>'}</ul></div><div><h3>Areas to improve</h3><ul>${(r.improvements||[]).map(x=>`<li>${escapeHtml(x)}</li>`).join('')||'<li>Continue practising with concrete examples.</li>'}</ul></div></div>${(r.suggested_practice||[]).length?`<div class="notice" style="margin-top:18px"><strong>Next practice steps</strong><ul>${r.suggested_practice.map(x=>`<li>${escapeHtml(x)}</li>`).join('')}</ul></div>`:''}<h2 style="margin-top:30px">Question review</h2><div>${(r.turns||[]).map((t,i)=>`<div class="turn-feedback"><strong>Q${i+1}. ${escapeHtml(t.question_text)}</strong><p class="muted">${escapeHtml(t.answer_text)}</p><p><strong>Feedback:</strong> ${escapeHtml(t.feedback.suggested_improvement||'Keep practising.')}</p></div>`).join('')||'<p class="muted">No answers were recorded.</p>'}</div><div class="button-row"><button class="primary" onclick="landing()">Practice again</button></div></div></div>`);
}
landing();
