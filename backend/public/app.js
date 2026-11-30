// Live Server hosts the frontend on :5500; Express hosts the API and uploaded images on :5000.
const LIVE_SERVER = window.location.port === '5500';
const API_ORIGIN = LIVE_SERVER ? `${window.location.protocol}//${window.location.hostname}:5000` : '';
const API = `${API_ORIGIN}/api`;
let currentUser = null;
let itemsCache = [];
const app = document.querySelector('#app');
const navActions = document.querySelector('#nav-actions');
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const dateFmt = value => value ? new Date(value).toLocaleDateString(undefined,{day:'numeric',month:'short',year:'numeric'}) : 'Date not set';
const idOf = value => typeof value === 'object' ? value?._id : value;
const toast = (message, error=false) => {
  const el=document.createElement('div'); el.className=`toast ${error?'error':''}`; el.textContent=message;
  document.querySelector('#toast-region').append(el); setTimeout(()=>el.remove(),3600);
};
async function api(path, options={}) {
  const opts={credentials:'include',...options,headers:{...(options.body instanceof FormData?{}:{'Content-Type':'application/json'}),...(options.headers||{})}};
  let res;
  try { res=await fetch(`${API}${path}`,opts); }
  catch { throw new Error(`CampusFind API is offline at ${API_ORIGIN || location.origin}. Start MongoDB, then run "npm run dev" in the CampusFind folder.`); }
  const data=await res.json().catch(()=>({message:'Unexpected server response.'}));
  if(!res.ok) throw new Error(data.message||'Request failed.');
  return data;
}
function updateNav(){
  navActions.innerHTML=currentUser
    ? `<span class="small muted">Hi, ${esc(currentUser.name.split(' ')[0])}</span><a class="button button-quiet" href="#dashboard">Dashboard</a><button class="button button-light" id="logout-btn">Log out</button>`
    : `<a class="button button-quiet" href="#login">Log in</a><a class="button button-light" href="#register">Get started</a>`;
  document.querySelector('#logout-btn')?.addEventListener('click',async()=>{try{await api('/admin/lock',{method:'POST'}).catch(()=>{});await api('/auth/logout',{method:'POST'});currentUser=null;updateNav();location.hash='#home';toast('You are logged out.')}catch(e){toast(e.message,true)}});
}
function itemCard(item){
  const imageUrl=item.imageUrl?.startsWith('/uploads/')?`${API_ORIGIN}${item.imageUrl}`:item.imageUrl;
  const image=imageUrl?`<img class="item-image" src="${esc(imageUrl)}" alt="${esc(item.title)}">`:`<div class="item-image placeholder" aria-hidden="true">${item.type==='lost'?'?':'✓'}</div>`;
  return `<article class="item-card glass">${image}<div class="item-body"><div class="item-top"><span class="badge ${esc(item.type)}">${esc(item.type)}</span><span class="item-meta">${dateFmt(item.dateOccurred)}</span></div><h3>${esc(item.title)}</h3><div class="item-meta">⌖ ${esc(item.location)} · ${esc(item.category)}</div><a class="button button-quiet button-small" href="#item/${item._id}">View details</a></div></article>`;
}
function homeView(){
 app.innerHTML=`<section class="hero"><div class="eyebrow">A little help goes a long way</div><h1>Lost something? <em>Found something?</em></h1><p>CampusFind brings our campus community together to return misplaced belongings to the people who miss them.</p><form id="hero-search" class="hero-search glass"><input name="q" placeholder="Search items, places or keywords…" aria-label="Search listings"><button class="button button-light">Explore listings →</button></form><div style="margin-top:18px"><a class="button button-quiet" href="#report">＋ Report a lost or found item</a></div></section>
 <div class="section-head"><div><div class="eyebrow">Community listings</div><h2>Recently reported</h2></div><a class="button button-quiet" href="#explore">View all listings</a></div><div id="recent-items" class="item-grid"><div class="empty-state glass">Loading listings…</div></div>`;
 document.querySelector('#hero-search').addEventListener('submit',e=>{e.preventDefault();location.hash=`#explore?q=${encodeURIComponent(new FormData(e.currentTarget).get('q'))}`});
 loadRecent();
}
async function loadRecent(){
 try{const {items}=await api('/items?sort=newest');itemsCache=items;document.querySelector('#recent-items').innerHTML=items.length?items.slice(0,6).map(itemCard).join(''):'<div class="empty-state glass">No listings yet. Be the first to report an item.</div>'}
 catch(e){document.querySelector('#recent-items').innerHTML=`<div class="notice">${esc(e.message)}</div>`}
}
function exploreView(query=''){
 app.innerHTML=`<div class="eyebrow">Browse campus reports</div><div class="section-head"><h1 class="page-heading">Explore listings</h1><a class="button button-light" href="#report">＋ Report item</a></div>
 <form id="filters" class="filters"><input name="q" placeholder="Search keywords…" value="${esc(query)}"><select name="type"><option value="">All listing types</option><option value="lost">Lost</option><option value="found">Found</option></select><select name="category"><option value="">All categories</option>${['Electronics','ID & Cards','Bags','Books & Stationery','Clothing','Accessories','Keys','Other'].map(x=>`<option>${x}</option>`).join('')}</select><input name="location" placeholder="Building / location"><select name="sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="title">Name A–Z</option></select></form>
 <div id="duplicate-hint" class="notice" hidden></div><div id="explore-results" class="item-grid"></div>`;
 const form=document.querySelector('#filters');
 const run=async()=>{const params=new URLSearchParams(new FormData(form));try{const {items}=await api(`/items?${params}`);itemsCache=items;document.querySelector('#explore-results').innerHTML=items.length?items.map(itemCard).join(''):'<div class="empty-state glass">No matching items. Try changing your filters.</div>';
 const q=form.elements.q.value.trim();const similar=q?items.filter(x=>(x.title+' '+x.description).toLowerCase().includes(q.toLowerCase())):[];const hint=document.querySelector('#duplicate-hint');hint.hidden=!similar.length;hint.textContent=similar.length?`Possible matching reports found: ${similar.slice(0,3).map(x=>x.title).join(', ')}. Check these before creating a duplicate report.`:''}
 catch(e){toast(e.message,true)}};
 form.addEventListener('input',()=>{clearTimeout(form._timer);form._timer=setTimeout(run,250)});form.addEventListener('change',run);run();
}
function authView(mode){
 const register=mode==='register';
 app.innerHTML=`<section class="panel glass auth-panel"><div class="eyebrow">Welcome to CampusFind</div><h1 class="page-heading">${register?'Create your account':'Good to see you again'}</h1><p class="muted">${register?'Join the campus community and help reunite belongings.':'Log in to manage your reports and claims.'}</p><form id="auth-form" class="form-stack">${register?'<label>Full name<input name="name" required maxlength="80" autocomplete="name"></label>':''}<label>University email<input type="email" name="email" required autocomplete="email"></label><label>Password<input type="password" name="password" required minlength="8" autocomplete="${register?'new-password':'current-password'}"></label><button class="button button-light">${register?'Create account':'Log in'}</button></form><p class="muted small">${register?'Already registered?':'New to CampusFind?'} <a href="#${register?'login':'register'}" style="text-decoration:underline">${register?'Log in':'Create an account'}</a></p></section>`;
 document.querySelector('#auth-form').addEventListener('submit',async e=>{e.preventDefault();const body=Object.fromEntries(new FormData(e.currentTarget));try{const {user}=await api(`/auth/${mode}`,{method:'POST',body:JSON.stringify(body)});currentUser=user;updateNav();toast(register?'Account created. Welcome!':'Logged in successfully.');location.hash='#dashboard'}catch(err){toast(err.message,true)}});
}
function reportView(){
 if(!currentUser){location.hash='#login';toast('Please log in to report an item.');return}
 app.innerHTML=`<section class="panel glass"><div class="eyebrow">Help reunite an item</div><h1 class="page-heading">Make a report</h1><p class="muted">Share clear details so the right person can recognise the item.</p><form id="report-form" class="form-stack"><div class="form-grid"><label>Listing type<select name="type" required><option value="lost">I lost something</option><option value="found">I found something</option></select></label><label>Item name<input name="title" required maxlength="100" placeholder="e.g. Black water bottle"></label><label>Category<select name="category" required>${['Electronics','ID & Cards','Bags','Books & Stationery','Clothing','Accessories','Keys','Other'].map(x=>`<option>${x}</option>`).join('')}</select></label><label>Date lost / found<input type="date" name="dateOccurred" required max="${new Date().toISOString().slice(0,10)}"></label><label class="full">Campus location / building<input name="location" required maxlength="120" placeholder="e.g. Block B, Library, Cafeteria"></label><label class="full">Description<textarea name="description" required maxlength="1500" placeholder="Colour, brand, identifying marks and other useful details…"></textarea></label><label class="full">Optional image<input type="file" name="image" accept="image/png,image/jpeg,image/webp,image/gif"><span class="small muted">Image formats: JPG, PNG, WEBP or GIF. Maximum 5 MB.</span></label></div><div class="form-actions"><a class="button button-quiet" href="#home">Cancel</a><button class="button button-light">Publish report</button></div></form></section>`;
 document.querySelector('#report-form').addEventListener('submit',async e=>{e.preventDefault();const form=new FormData(e.currentTarget);try{const {item}=await api('/items',{method:'POST',body:form});toast('Your report is live.');location.hash=`#item/${item._id}`}catch(err){toast(err.message,true)}});
}
async function itemView(id){
 app.innerHTML='<div class="empty-state glass">Loading listing…</div>';
 try{const {item}=await api(`/items/${id}`);const imageUrl=item.imageUrl?.startsWith('/uploads/')?`${API_ORIGIN}${item.imageUrl}`:item.imageUrl;const mine=currentUser&&idOf(item.owner)===currentUser.id;
 app.innerHTML=`<div style="margin-bottom:18px"><a href="#explore" class="muted">← Back to listings</a></div><div class="detail-layout"><div>${imageUrl?`<img class="detail-image" src="${esc(imageUrl)}" alt="${esc(item.title)}">`:'<div class="detail-image placeholder" style="height:300px;display:grid;place-items:center;font:70px Instrument Serif">CampusFind</div>'}</div><section class="detail-copy glass"><span class="badge ${esc(item.type)}">${esc(item.type)}</span><h1>${esc(item.title)}</h1><p>${esc(item.description)}</p><div class="item-meta">⌖ ${esc(item.location)}</div><div class="item-meta">${esc(item.category)} · ${dateFmt(item.dateOccurred)}</div><div class="item-meta">Reported by ${esc(item.owner?.name||'Campus member')}</div><div style="margin-top:22px">${mine?'<div class="notice">This is your listing. You can manage it from your dashboard.</div>':item.status==='open'?currentUser?'<button id="claim-open" class="button button-light">Submit a claim</button>':'<a class="button button-light" href="#login">Log in to claim</a>':'<span class="badge">Listing '+esc(item.status)+'</span>'}</div><form id="claim-form" class="form-stack" hidden><label>Why is this item yours?<textarea name="message" required maxlength="1000" placeholder="Describe identifying details only the owner would know…"></textarea></label><label>Additional evidence (optional)<textarea name="evidence" maxlength="1000" placeholder="Purchase details, serial number, etc."></textarea></label><button class="button button-light">Send claim</button></form></section></div>`;
 document.querySelector('#claim-open')?.addEventListener('click',()=>document.querySelector('#claim-form').hidden=false);
 document.querySelector('#claim-form')?.addEventListener('submit',async e=>{e.preventDefault();try{await api(`/items/${id}/claims`,{method:'POST',body:JSON.stringify(Object.fromEntries(new FormData(e.currentTarget)))});toast('Claim submitted. You can track it in your dashboard.');location.hash='#dashboard'}catch(err){toast(err.message,true)}});
 }catch(e){app.innerHTML=`<div class="panel glass"><h2>Listing unavailable</h2><p class="muted">${esc(e.message)}</p><a class="button button-light" href="#explore">Browse listings</a></div>`}
}
function statusBadge(status){return `<span class="badge">${esc(status)}</span>`}
async function dashboardView(){
 if(!currentUser){location.hash='#login';return}
 app.innerHTML='<div class="empty-state glass">Loading your dashboard…</div>';
 try{
 const {listings,claimsSent,claimsReceived,stats}=await api('/dashboard/summary');
 app.innerHTML=`<div class="eyebrow">Your CampusFind activity</div><div class="section-head"><h1 class="page-heading">Your dashboard</h1><a class="button button-light" href="#report">＋ New report</a></div>
 <div class="stats-grid">${[['My listings',stats.totalListings],['Open listings',stats.openListings],['Claims sent',stats.claimsSent],['Claims received',stats.claimsReceived]].map(([a,b])=>`<div class="stat glass"><strong>${b}</strong><span>${a}</span></div>`).join('')}</div>
 <div class="dashboard-grid"><section class="panel glass wide"><div class="section-head"><h2>My reports</h2></div><div>${listings.length?listings.map(i=>`<div class="list-row"><div><h3><a href="#item/${i._id}">${esc(i.title)}</a></h3><p>${esc(i.type)} · ${esc(i.location)} · ${statusBadge(i.status)}</p></div><div class="row-actions"><button class="button button-quiet button-small" data-delete-item="${i._id}">Delete</button></div></div>`).join(''):'<p class="muted">You have not posted any reports yet.</p>'}</div></section>
 <section class="panel glass wide"><div class="section-head"><h2>Claims I've sent</h2></div>${claimsSent.length?claimsSent.map(c=>`<div class="list-row"><div><h3>${esc(c.item?.title||'Removed listing')}</h3><p>${statusBadge(c.status)} · ${dateFmt(c.createdAt)}</p></div></div>`).join(''):'<p class="muted">No claims sent yet.</p>'}</section>
 <section class="panel glass wide" style="grid-column:1/-1"><div class="section-head"><h2>Claims on my reports</h2></div>${claimsReceived.length?claimsReceived.map(c=>`<div class="list-row"><div><h3>${esc(c.item?.title||'Listing')} · ${esc(c.claimant?.name||'Student')}</h3><p>${esc(c.message)} ${c.evidence?`<br>Evidence: ${esc(c.evidence)}`:''}</p><p>${statusBadge(c.status)} · ${dateFmt(c.createdAt)}</p></div><div class="row-actions">${c.status==='pending'?`<button class="button button-light button-small" data-review="${c._id}" data-status="approved">Approve</button><button class="button button-quiet button-small" data-review="${c._id}" data-status="rejected">Reject</button>`:''}</div></div>`).join(''):'<p class="muted">No one has claimed your listings yet.</p>'}</section></div>
 ${currentUser.role==='admin'?'<div style="margin-top:22px"><a class="button button-light" href="#admin">Open admin dashboard →</a></div>':''}`;
 document.querySelectorAll('[data-delete-item]').forEach(b=>b.addEventListener('click',async()=>{if(!confirm('Delete this listing and its claims?'))return;try{await api(`/items/${b.dataset.deleteItem}`,{method:'DELETE'});toast('Listing deleted.');dashboardView()}catch(e){toast(e.message,true)}}));
 document.querySelectorAll('[data-review]').forEach(b=>b.addEventListener('click',async()=>{try{await api(`/claims/${b.dataset.review}/review`,{method:'PATCH',body:JSON.stringify({status:b.dataset.status})});toast(`Claim ${b.dataset.status}.`);dashboardView()}catch(e){toast(e.message,true)}}));
 }catch(e){app.innerHTML=`<div class="notice">${esc(e.message)}</div>`}
}
function adminGate(message=''){
 app.innerHTML=`<section class="panel glass auth-panel admin-gate"><div class="eyebrow">Restricted area</div><h1 class="page-heading">Admin dashboard</h1><p class="muted">Enter the administrator passcode to manage campus listings, claims, item status and basic statistics.</p>${message?`<div class="notice" role="alert">${esc(message)}</div>`:''}<form id="admin-access-form" class="form-stack"><label>Administrator passcode<input type="password" name="password" required autocomplete="current-password" autofocus></label><button class="button button-light">Unlock admin dashboard</button></form><p class="muted small">Access expires automatically after four hours. Admin actions are recorded against this restricted session.</p></section>`;
 document.querySelector('#admin-access-form').addEventListener('submit',async e=>{e.preventDefault();const password=new FormData(e.currentTarget).get('password');try{await api('/admin/unlock',{method:'POST',body:JSON.stringify({password})});toast('Admin dashboard unlocked.');adminView()}catch(err){adminGate(err.message)}});
}
async function adminView(){
 app.innerHTML='<div class="empty-state glass">Checking administrator access…</div>';
 try{await api('/admin/session')}catch(e){adminGate(e.message.includes('API is offline')||e.message.includes('configured')?e.message:'');return}
 try{const [{stats},{items},{claims},{users}]=await Promise.all([api('/admin/stats'),api('/admin/items'),api('/admin/claims'),api('/admin/users')]);
 app.innerHTML=`<div class="eyebrow">CampusFind control centre</div><div class="section-head admin-heading"><div><h1 class="page-heading">Admin dashboard</h1><p class="muted">Moderate listings, resolve claims and manage student access.</p></div><div class="row-actions"><a class="button button-quiet" href="#home">Return to site</a><button id="admin-lock" class="button button-quiet">Lock admin</button></div></div><div class="stats-grid">${[['Users',stats.users],['Active students',stats.activeUsers],['Listings',stats.items],['Lost reports',stats.lost],['Found reports',stats.found],['Pending claims',stats.pendingClaims],['Resolved items',stats.resolved]].map(([k,v])=>`<div class="stat glass"><strong>${Number(v)||0}</strong><span>${esc(k)}</span></div>`).join('')}</div>
 <section class="panel glass wide admin-section"><div class="admin-section-head"><div><div class="eyebrow">Content review</div><h2>Listing moderation</h2></div><span class="badge">${items.length} shown</span></div>${items.length?items.map(i=>`<div class="list-row admin-row"><div class="admin-row-copy"><h3>${esc(i.title)}</h3><p>${esc(i.owner?.name||'Campus member')} · ${esc(i.owner?.email||'')} · ${esc(i.type)} · ${esc(i.location)}</p><p>${statusBadge(i.status)} · ${dateFmt(i.createdAt)}</p></div><div class="row-actions"><label class="admin-status-label">Listing status<select aria-label="Status for ${esc(i.title)}" data-admin-status="${i._id}">${['open','claimed','resolved','hidden'].map(s=>`<option value="${s}" ${s===i.status?'selected':''}>${s[0].toUpperCase()+s.slice(1)}</option>`).join('')}</select></label><button class="button button-danger button-small" data-admin-delete="${i._id}">Delete listing</button></div></div>`).join(''):'<p class="empty-state">No listings are available for moderation yet.</p>'}</section>
 <section class="panel glass wide admin-section"><div class="admin-section-head"><div><div class="eyebrow">Community follow-up</div><h2>Claim review</h2></div><span class="badge">${claims.filter(c=>c.status==='pending').length} pending</span></div>${claims.length?claims.map(c=>`<div class="list-row admin-row"><div class="admin-row-copy"><h3>${esc(c.item?.title||'Removed listing')} · ${esc(c.claimant?.name||'Student')}</h3><p>${esc(c.claimant?.email||'')} · Submitted ${dateFmt(c.createdAt)}</p><p>${esc(c.message)}${c.evidence?`<br><span class="muted">Evidence: ${esc(c.evidence)}</span>`:''}</p><p>${statusBadge(c.status)}</p></div><div class="row-actions">${c.status==='pending'?`<button class="button button-light button-small" data-admin-claim="${c._id}" data-status="approved">Approve</button><button class="button button-quiet button-small" data-admin-claim="${c._id}" data-status="rejected">Reject</button>`:'<span class="muted small">Reviewed</span>'}</div></div>`).join(''):'<p class="empty-state">No claims have been submitted.</p>'}</section>
 <section class="panel glass wide admin-section"><div class="admin-section-head"><div><div class="eyebrow">Account access</div><h2>Student accounts</h2></div><span class="badge">${users.length} shown</span></div>${users.length?users.map(u=>`<div class="list-row admin-row"><div class="admin-row-copy"><h3>${esc(u.name)}</h3><p>${esc(u.email)} · Joined ${dateFmt(u.createdAt)}</p><p>${u.isActive?'<span class="badge">Active</span>':'<span class="badge">Suspended</span>'}</p></div><div class="row-actions">${u.role==='student'?`<button class="button ${u.isActive?'button-quiet':'button-light'} button-small" data-admin-user="${u._id}" data-active="${u.isActive?'false':'true'}">${u.isActive?'Suspend account':'Restore account'}</button>`:'<span class="badge">Administrator</span>'}</div></div>`).join(''):'<p class="empty-state">No student accounts have been created yet.</p>'}</section>`;
 document.querySelector('#admin-lock').addEventListener('click',async()=>{try{await api('/admin/lock',{method:'POST'});toast('Admin dashboard locked.');adminGate()}catch(e){toast(e.message,true)}});
 document.querySelectorAll('[data-admin-status]').forEach(s=>s.addEventListener('change',async()=>{try{await api(`/admin/items/${s.dataset.adminStatus}/status`,{method:'PATCH',body:JSON.stringify({status:s.value})});toast('Listing status updated.')}catch(e){toast(e.message,true);adminView()}}));
 document.querySelectorAll('[data-admin-delete]').forEach(b=>b.addEventListener('click',async()=>{if(!confirm('Permanently delete this listing and its claims?'))return;try{await api(`/admin/items/${b.dataset.adminDelete}`,{method:'DELETE'});toast('Listing and its claims deleted.');adminView()}catch(e){toast(e.message,true)}}));
 document.querySelectorAll('[data-admin-claim]').forEach(b=>b.addEventListener('click',async()=>{const action=b.dataset.status;if(!confirm(`${action==='approved'?'Approve this claim':'Reject this claim'}?`))return;try{await api(`/admin/claims/${b.dataset.adminClaim}/review`,{method:'PATCH',body:JSON.stringify({status:action})});toast(`Claim ${action}.`);adminView()}catch(e){toast(e.message,true)}}));
 document.querySelectorAll('[data-admin-user]').forEach(b=>b.addEventListener('click',async()=>{const active=b.dataset.active==='true';if(!confirm(`${active?'Restore':'Suspend'} access for ${b.closest('.list-row').querySelector('h3').textContent}?`))return;try{await api(`/admin/users/${b.dataset.adminUser}/status`,{method:'PATCH',body:JSON.stringify({isActive:active})});toast(`Student account ${active?'restored':'suspended'}.`);adminView()}catch(e){toast(e.message,true)}}));
 }catch(e){app.innerHTML=`<div class="notice">${esc(e.message)}</div>`}
}
async function route(){
 const hash=location.hash.slice(1)||'home';const [path,query='']=hash.split('?');window.scrollTo(0,0);
 if(path==='home')homeView();else if(path==='explore')exploreView(new URLSearchParams(query).get('q')||'');else if(path==='login'||path==='register')authView(path);else if(path==='report')reportView();else if(path==='dashboard')dashboardView();else if(path==='admin')adminView();else if(path.startsWith('item/'))itemView(path.split('/')[1]);else homeView();
}
document.querySelector('#menu-toggle').addEventListener('click',()=>{const nav=document.querySelector('.desktop-nav');nav.classList.toggle('open');document.querySelector('#menu-toggle').setAttribute('aria-expanded',String(nav.classList.contains('open')))});
document.querySelectorAll('.desktop-nav a').forEach(a=>a.addEventListener('click',()=>document.querySelector('.desktop-nav').classList.remove('open')));
window.addEventListener('hashchange',route);
const heroVideo=document.querySelector('#hero-video');
if(heroVideo){
 heroVideo.playbackRate=.5;
 heroVideo.addEventListener('loadedmetadata',()=>{heroVideo.playbackRate=.5;heroVideo.play().catch(()=>{});},{once:true});
 heroVideo.addEventListener('playing',()=>heroVideo.closest('.space-backdrop')?.classList.add('video-ready'),{once:true});
}
try{const {user}=await api('/auth/me');currentUser=user}catch{}updateNav();route();
