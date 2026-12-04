const API_BASE="https://sssc-api-0nwo.onrender.com/api";
const $=s=>document.querySelector(s);
const tokenKey="sssc_admin_token";
let token=sessionStorage.getItem(tokenKey);
let studentRecords=[];
let studentPage=1;
let studentSearchTimer=null;
const api=async(path,options={})=>{const response=await fetch(API_BASE+path,{...options,headers:{"Content-Type":"application/json",...(token?{Authorization:"Bearer "+token}:{}),...(options.headers||{})}});const data=await response.json().catch(()=>({}));if(!response.ok)throw new Error(data.error||"Request failed ("+response.status+")");return data};
const notice=(message)=>{$("#notice").textContent=message||""};
const escapeHtml=value=>String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function showView(name){document.querySelectorAll(".view").forEach(v=>v.hidden=true);$("#"+name+"View").hidden=false;document.querySelectorAll(".nav-item").forEach(b=>b.classList.toggle("active",b.dataset.view===name));$("#pageTitle").textContent=({overview:"Dashboard overview",users:"Student accounts",listings:"Scholarships & opportunities",events:"Events",posts:"Community posts",messages:"Contact messages"})[name]||"Dashboard";}
async function boot(){try{const me=await api("/auth/me");if(me.user.role!=="admin")throw new Error("This account does not have administrator permissions.");$("#loginPanel").hidden=true;$("#dashboardContent").hidden=false;$("#adminIdentity").textContent=me.user.full_name;await loadOverview();showView("overview");}catch(error){sessionStorage.removeItem(tokenKey);token=null;$("#loginPanel").hidden=false;$("#dashboardContent").hidden=true;if(error.message==="Failed to fetch")$("#loginError").textContent="The SSSC backend is not reachable right now. The server may be offline or its database configuration is incomplete. Please contact the administrator or try again after the API is restored.";else $("#loginError").textContent=error.message;}}
$("#adminLoginForm").addEventListener("submit",async e=>{e.preventDefault();const form=new FormData(e.currentTarget);$("#loginError").textContent="Signing in…";try{const data=await api("/auth/login",{method:"POST",body:JSON.stringify({email:form.get("email"),password:form.get("password")})});token=data.access_token;sessionStorage.setItem(tokenKey,token);await boot();}catch(error){$("#loginError").textContent=error.message;}});
$("#logoutButton").addEventListener("click",()=>{sessionStorage.removeItem(tokenKey);token=null;location.reload()});
$("#adminNav").addEventListener("click",async e=>{const button=e.target.closest("[data-view]");if(!button)return;const view=button.dataset.view;showView(view);if(view!=="overview")await loadView(view)});
document.addEventListener("click",async e=>{const go=e.target.closest("[data-go]");if(go){showView(go.dataset.go);await loadView(go.dataset.go)}const refresh=e.target.closest("[data-refresh]");if(refresh)await loadView(refresh.dataset.refresh);const del=e.target.closest("[data-delete]");if(del&&confirm("Delete this record? This action cannot be undone.")){try{await api(del.dataset.delete,{method:"DELETE"});notice("Record deleted.");await loadView(del.dataset.refresh);await loadOverview()}catch(error){notice(error.message)}}const profile=e.target.closest("[data-student-view]");if(profile)showStudentProfile(profile.dataset.studentView);const role=e.target.closest("[data-role-save]");if(role){const select=role.parentElement.querySelector("select");const nextRole=select.value;if(!confirm("Change this account role to "+nextRole+"? This affects its permissions."))return;try{await api("/admin/users/"+role.dataset.roleSave+"/role",{method:"PATCH",body:JSON.stringify({role:nextRole})});notice("User role updated.");await loadUsers(studentPage);await loadOverview();}catch(error){notice(error.message);await loadUsers(studentPage)}}});
async function loadOverview(){try{const d=await api("/admin/dashboard");const cards=[
["♙","User accounts",d.users,"Registered accounts across SSSC"],
["◇","Published scholarships",d.scholarships,"Verified listings visible to students"],
["◷","Awaiting verification",d.scholarship_review,"Scholarship leads not yet public"],
["✦","Opportunities",d.opportunities,"Published career and academic opportunities"],
["▣","Events",d.events,"Events listed on the platform"],
["✉","Contact messages",d.contact_messages,"Messages received from visitors"],
["☷","Community posts",d.posts,"Posts shared by students"]
];$("#statsGrid").innerHTML=cards.map(([icon,label,value,description])=>'<article class="stat-card"><div class="stat-top"><span class="stat-icon">'+icon+'</span><span class="stat-label">'+escapeHtml(label)+'</span></div><strong>'+Number(value||0).toLocaleString()+'</strong><small>'+escapeHtml(description)+'</small></article>').join("");const listingData=await api("/admin/listings");const scholarshipItems=(listingData.items||[]).filter(x=>x.kind==="scholarship");const overviewList=$("#overviewScholarshipList");const overviewCount=$("#overviewScholarshipCount");if(overviewCount)overviewCount.textContent=scholarshipItems.length+" scholarship records";if(overviewList)overviewList.innerHTML=scholarshipItems.map(listingRecord).join("")||"<p>No scholarship records have been discovered yet.</p>";const date=$("#overviewDate");if(date)date.textContent=new Intl.DateTimeFormat(undefined,{weekday:"long",day:"numeric",month:"long",year:"numeric"}).format(new Date());notice("");}catch(error){notice("Could not load dashboard data: "+error.message)}}
async function loadUsers(page=studentPage){
 const params=new URLSearchParams({page:String(page),per_page:"25"});
 const q=$("#studentSearch").value.trim(),role=$("#studentRoleFilter").value,country=$("#studentCountryFilter").value;
 if(q)params.set("q",q);if(role)params.set("role",role);if(country)params.set("country",country);
 try{
  const d=await api("/admin/users?"+params.toString());studentRecords=d.users;studentPage=d.pagination.page;
  const counts=d.counts||{};
  $("#studentSummary").innerHTML=[["Total accounts",counts.all||0],["Students",counts.students||0],["Moderators",counts.moderators||0],["Administrators",counts.admins||0]].map(([label,value])=>'<article class="student-stat"><span>'+escapeHtml(label)+'</span><strong>'+Number(value).toLocaleString()+'</strong></article>').join("");
  const countrySelect=$("#studentCountryFilter"),selected=countrySelect.value;
  countrySelect.innerHTML='<option value="">All countries</option>'+d.countries.map(x=>'<option value="'+escapeHtml(x)+'">'+escapeHtml(x)+'</option>').join("");
  countrySelect.value=selected;
  $("#usersTable").innerHTML=d.users.map(u=>{
   const joined=u.created_at?new Date(u.created_at).toLocaleDateString():"—";
   const initials=(u.full_name||"S").split(/\s+/).slice(0,2).map(x=>x[0]||"").join("").toUpperCase();
   return '<tr><td><div class="student-name-cell"><span class="student-avatar">'+escapeHtml(initials)+'</span><span><strong>'+escapeHtml(u.full_name)+'</strong><small>'+escapeHtml(u.email)+'</small></span></div></td><td><strong>'+escapeHtml(u.country||"Not provided")+'</strong><small class="table-subline">'+escapeHtml(u.university||"University not provided")+'</small></td><td>'+escapeHtml(u.course||"Not provided")+'</td><td><span class="role-pill role-'+escapeHtml(u.role)+'">'+escapeHtml(u.role)+'</span></td><td>'+escapeHtml(joined)+'</td><td><div class="student-row-actions"><button class="secondary" data-student-view="'+u.id+'">View</button><select class="role-select" aria-label="Change role for '+escapeHtml(u.full_name)+'"><option value="student" '+(u.role==="student"?"selected":"")+'>Student</option><option value="moderator" '+(u.role==="moderator"?"selected":"")+'>Moderator</option><option value="admin" '+(u.role==="admin"?"selected":"")+'>Admin</option></select><button class="secondary role-save" data-role-save="'+u.id+'">Save</button></div></td></tr>';
  }).join("")||'<tr><td colspan="6" class="student-empty">No accounts match your filters.</td></tr>';
  const total=d.pagination.total,start=total?((studentPage-1)*25+1):0,end=Math.min(studentPage*25,total),pages=d.pagination.pages;
  $("#studentResultCount").textContent="Showing "+start+"–"+end+" of "+total+" accounts";
  $("#studentPageInfo").textContent=total+" total";
  $("#studentPageLabel").textContent="Page "+studentPage+" of "+pages;
  $("#studentPrev").disabled=studentPage<=1;$("#studentNext").disabled=studentPage>=pages;
  notice("");
 }catch(error){notice("Unable to load student accounts: "+error.message)}
}
function showStudentProfile(id){
 const u=studentRecords.find(x=>String(x.id)===String(id));if(!u)return;
 const fields=[["Full name",u.full_name],["Email address",u.email],["Country",u.country],["University",u.university],["Course / programme",u.course],["Account role",u.role],["Joined",u.created_at?new Date(u.created_at).toLocaleString():"—"],["About",u.bio]];
 $("#studentDetailTitle").textContent=u.full_name||"Student details";
 $("#studentDetailBody").innerHTML='<div class="student-profile-grid">'+fields.filter(x=>x[1]).map(([label,value])=>'<div class="student-profile-field"><small>'+escapeHtml(label)+'</small><strong>'+escapeHtml(value)+'</strong></div>').join("")+'</div>';
 $("#studentDetailBackdrop").hidden=false;
}
$("#studentSearch").addEventListener("input",()=>{clearTimeout(studentSearchTimer);studentSearchTimer=setTimeout(()=>loadUsers(1),300)});
$("#studentRoleFilter").addEventListener("change",()=>loadUsers(1));
$("#studentCountryFilter").addEventListener("change",()=>loadUsers(1));
$("#clearStudentFilters").addEventListener("click",()=>{$("#studentSearch").value="";$("#studentRoleFilter").value="";$("#studentCountryFilter").value="";loadUsers(1)});
$("#studentPrev").addEventListener("click",()=>loadUsers(Math.max(1,studentPage-1)));
$("#studentNext").addEventListener("click",()=>loadUsers(studentPage+1));
$("#studentDetailClose").addEventListener("click",()=>$("#studentDetailBackdrop").hidden=true);
$("#studentDetailBackdrop").addEventListener("click",e=>{if(e.target.id==="studentDetailBackdrop")e.currentTarget.hidden=true});
async function loadView(view){try{if(view==="users"){await loadUsers(1)}
if(view==="listings"){const d=await api("/admin/listings");$("#listingsList").innerHTML=d.items.map(listingRecord).join("")||"<p>No listings yet.</p>"}
if(view==="events"){const d=await api("/admin/events");$("#eventsList").innerHTML=d.events.map(x=>record(x.title,new Date(x.event_date).toLocaleString()+" · "+(x.location||"Location not set"),x.description,"/admin/events/"+x.id,"events")).join("")||"<p>No events yet.</p>"}
if(view==="posts"){const d=await api("/admin/posts");$("#postsList").innerHTML=d.posts.map(x=>record(x.title,x.author?.full_name||"Member",x.body,"/admin/posts/"+x.id,"posts")).join("")||"<p>No community posts yet.</p>"}
if(view==="messages"){const d=await api("/admin/contact-messages");$("#messagesList").innerHTML=d.messages.map(x=>'<article class="record"><div><h3>'+escapeHtml(x.subject||"Message from "+x.name)+'</h3><small>'+escapeHtml(x.name)+' · '+escapeHtml(x.email)+' · '+new Date(x.created_at).toLocaleString()+'</small><p>'+escapeHtml(x.message)+'</p></div></article>').join("")||"<p>Your inbox is empty.</p>"}notice("");}catch(error){notice(error.message)}}
function record(title,meta,description,deletePath,refresh){return '<article class="record"><div><h3>'+escapeHtml(title)+'</h3><small>'+escapeHtml(meta)+'</small><p>'+escapeHtml(description)+'</p></div><button class="danger" data-delete="'+deletePath+'" data-refresh="'+refresh+'">Delete</button></article>'}
function listingRecord(x){
 const pending=x.status==="pending_review";
 const sourceFromDescription=(x.description||"").split("SOURCE ARTICLE:")[1];
 const discovered=x.source_url||(sourceFromDescription?sourceFromDescription.trim().split(String.fromCharCode(10))[0]:"");
 const fundingOptions=[["fully_funded","Fully funded"],["partially_funded","Partially funded"],["tuition_only","Tuition only"],["stipend_only","Stipend only"],["other","Other / mixed package"]];
 const selected=(value,current)=>value===current?" selected":"";
 const check=(key,label)=>'<label class="verify-check"><input type="checkbox" name="'+key+'"> '+label+'</label>';
 const review=pending?'<details class="verification-panel"><summary>Review evidence and verify before publishing</summary><form class="verification-form" data-listing-id="'+x.id+'">'+
 '<label>Official provider notice / source URL<input name="source_url" type="url" required value="'+escapeHtml(discovered)+'" placeholder="https://official-provider.org/scholarship"></label>'+
 '<label>South Sudanese eligibility summary<textarea name="eligibility_summary" required rows="2" placeholder="State whether South Sudanese citizens are eligible and any restrictions."></textarea></label>'+
 '<label>Funding type<select name="funding_type" required><option value="">Select confirmed funding type</option>'+fundingOptions.map(([v,l])=>'<option value="'+v+'">'+l+'</option>').join("")+'</select></label>'+
 '<label>What the award actually covers<textarea name="funding_details" required rows="2" placeholder="Tuition, stipend, accommodation, insurance, travel; state exclusions too."></textarea></label>'+
 '<div class="verify-two"><label>Application status<select name="application_status" required><option value="">Confirm current status</option><option value="open">Open now</option><option value="upcoming">Upcoming / not open yet</option><option value="closed">Closed</option></select></label><label>Deadline (leave blank if none / not announced)<input name="deadline" type="date" value="'+escapeHtml(x.deadline||"")+'"></label></div>'+
 '<label>Application link (if separate from official notice)<input name="application_url" type="url" value="'+escapeHtml(x.application_url||"")+'" placeholder="https://apply.official-provider.org"></label>'+
 '<label>Internal verification notes<textarea name="verification_notes" rows="2" placeholder="Record contact confirmation, date checked, conditions or uncertainty."></textarea></label>'+
 '<div class="verify-checklist"><strong>Confirm each check against the official provider:</strong>'+check("official_source","I opened the original official provider notice (not just a news article).")+check("eligibility","I checked nationality, residence, study level and other eligibility conditions.")+check("funding","I checked the exact funding package and exclusions.")+check("deadline_checked","I checked the deadline and whether applications are open, upcoming or closed.")+check("application_link","I tested the application link or confirmed the official application route.")+'</div>'+
 '<button class="primary" type="submit">Complete verification &amp; publish</button></form></details>':'';
 return '<article class="record scholarship-record"><div><h3>'+escapeHtml(x.title)+'</h3><small>'+escapeHtml(x.kind+' · '+(x.organization||'No organization')+' · Status: '+(x.status||'published')+' · Verification: '+(x.verification_status||'not recorded'))+'</small><p>'+escapeHtml(x.description)+'</p>'+(x.source_url?'<p><strong>Discovered source:</strong> <a href="'+escapeHtml(x.source_url)+'" target="_blank" rel="noopener noreferrer">Open source article</a></p>':'')+'</div><div class="record-actions">'+review+(pending?'<button class="danger" type="button" data-reject-listing="'+x.id+'">Reject lead</button>':'')+'<button class="danger" data-delete="/admin/listings/'+x.id+'" data-refresh="listings">Delete</button></div></article>';
}
$("#listingForm").addEventListener("submit",async e=>{e.preventDefault();const d=Object.fromEntries(new FormData(e.currentTarget));try{await api("/admin/listings",{method:"POST",body:JSON.stringify(d)});e.currentTarget.reset();notice("Scholarship submitted for verification; it has not been published.");await loadView("listings");await loadOverview()}catch(error){notice(error.message)}});
$("#eventForm").addEventListener("submit",async e=>{e.preventDefault();const d=Object.fromEntries(new FormData(e.currentTarget));d.event_date=new Date(d.event_date).toISOString();try{await api("/admin/events",{method:"POST",body:JSON.stringify(d)});e.currentTarget.reset();notice("Event created.");await loadView("events");await loadOverview()}catch(error){notice(error.message)}});
$("#overviewRefresh")?.addEventListener("click",loadOverview);
$("#overviewScholarshipRefresh")?.addEventListener("click",loadOverview);

const verifiedStarterCollection=[
{kind:"scholarship",title:"Chinese Government Scholarship (CGS) 2027/2028",organization:"China Scholarship Council / Chinese Embassy in South Sudan",country:"China",application_url:"https://ss.china-embassy.gov.cn/eng/zytx/202610/t20261023_12046188.htm",deadline:"2027-02-05",description:"STATUS: OPEN as verified 5 December 2026. ELIGIBILITY: South Sudanese citizens, including those living abroad, subject to the programme and university requirements. LEVELS: Undergraduate, Master's, doctoral and other eligible study/research tracks under the annual call. SUPPORT: Tuition, university accommodation or accommodation subsidy, living allowance and comprehensive medical insurance. International travel is not covered. IMPORTANT: Applicants need a pre-admission document; undergraduate applicants also need a CSCA score report. DEADLINE: 5 February 2027 for hard-copy submission to the Chinese Embassy in Juba; check the official notice for delivery requirements. APPLY / READ OFFICIAL NOTICE: https://ss.china-embassy.gov.cn/eng/zytx/202610/t20261023_12046188.htm | APPLICATION PORTAL: https://www.campuschina.org/ | FAQ: https://ss.china-embassy.gov.cn/eng/zytx/202611/t20261103_12052502.htm | SSSC verification date: 5 December 2026. Confirm programme-specific requirements before applying."},
{kind:"scholarship",title:"CAS-ANSO Scholarship 2027",organization:"Alliance of International Science Organizations (ANSO)",country:"China",application_url:"https://www.anso.org.cn/programmes/talent/",deadline:"2027-02-28",description:"STATUS: OPEN as verified 5 December 2026. LEVELS: Master's and PhD study at USTC, UCAS and eligible CAS institutes in China. AWARDS: The 2027 call announces approximately 100–200 Master's awards and 300 PhD awards. SUPPORT: Scholarship support is provided under the official CAS-ANSO award terms; consult the call for the exact package, duration and conditions. ELIGIBILITY: Applicants must meet the programme's nationality, age, academic, admission and language requirements; check the current call carefully. DEADLINE: 28 February 2027, Beijing Time. OFFICIAL DETAILS AND APPLICATION: https://www.anso.org.cn/programmes/talent/ | SSSC verification date: 5 December 2026. South Sudanese applicants should confirm eligibility and programme fit with ANSO and the host institution."},
{kind:"scholarship",title:"France Excellence Eiffel Scholarship 2027",organization:"Campus France / French Ministry for Europe and Foreign Affairs",country:"France",application_url:"https://www.campusfrance.org/en/france-excellence-eiffel-scholarship-program",deadline:"2027-01-06",description:"STATUS: 2027 institutional call OPEN as verified 5 December 2026. LEVELS: Master's and PhD. AGE LIMITS: Generally up to 29 for Master's and 35 for PhD, subject to the official call. SUPPORT: Monthly allowance and specified services/support; tuition fees are NOT covered by the Eiffel programme. APPLICATION ROUTE: Students cannot apply directly. A French higher-education institution must select and nominate the candidate. DEADLINE: 6 January 2027 is the institutional submission deadline; an individual university may set an earlier internal deadline. CONTACT eligible French universities immediately. OFFICIAL DETAILS: https://www.campusfrance.org/en/france-excellence-eiffel-scholarship-program | SSSC verification date: 5 December 2026. Check the university's own nomination process and current rules."},
{kind:"scholarship",title:"University of Johannesburg International Student Fund 2027",organization:"University of Johannesburg",country:"South Africa",application_url:"https://ulink.uj.ac.za/notices/uploads/-8584066619865571369.pdf",deadline:"2026-12-31",description:"STATUS: APPLICATION WINDOW OPEN 1–31 December 2026, according to the official UJ notice. ELIGIBILITY IS LIMITED: This fund is for qualifying international undergraduate students already enrolled at the University of Johannesburg; it is not a general scholarship to enter UJ from abroad. AWARD: Assistance is subject to the fund's criteria, academic performance and fee-payment requirements. DEADLINE: 31 December 2026. READ THE OFFICIAL NOTICE AND CHECK THE CONDITIONS: https://ulink.uj.ac.za/notices/uploads/-8584066619865571369.pdf | SSSC verification date: 5 December 2026. Applicants should confirm their individual eligibility with UJ before relying on the fund."},
{kind:"scholarship",title:"IfP South Sudan Scholarship Programme – 2027 Cohort",organization:"Initiative for Peace (IfP) South Sudan",country:"Rwanda",application_url:"https://ifpsouthsudan.org/scholarship/scholarship-updates",deadline:null,description:"STATUS: UPCOMING. Applications are announced to open on 1 February 2027, with the first cohort planned for August 2027. ELIGIBILITY: Intended for young South Sudanese; detailed eligibility and selection criteria are to be published by the programme. SUPPORT: Announced as a fully funded four-year university education in Rwanda, including tuition, accommodation, travel and peacebuilding/leadership development. DEADLINE: Not yet announced; do not treat this listing as an open application. FOLLOW OFFICIAL UPDATES: https://ifpsouthsudan.org/scholarship/scholarship-updates | SSSC verification date: 5 December 2026. Recheck the official page when applications open for final eligibility and terms."},
{kind:"scholarship",title:"Türkiye Scholarships – 2027 Application Cycle (Dates Awaiting Confirmation)",organization:"Presidency for Turks Abroad and Related Communities (YTB)",country:"Türkiye",application_url:"https://www.turkiyeburslari.gov.tr/",deadline:null,description:"STATUS: EXPECTED / NOT YET CONFIRMED OPEN for 2027 as of 5 December 2026. LEVELS: Undergraduate, Master's and PhD. TYPICAL SUPPORT: University placement, tuition, monthly stipend, accommodation, health insurance, Turkish language course and flight ticket, subject to the official programme terms. TIMING: The annual application period is typically around 10 January–20 February, but the 2027 dates have not yet been officially confirmed. ELIGIBILITY: Depends on level, age, academic achievement and programme rules. APPLY ONLY WHEN THE 2027 CALL IS PUBLISHED: https://www.turkiyeburslari.gov.tr/ | OFFICIAL ELIGIBILITY / TIMELINE INFORMATION: https://www.ytb.gov.tr/en/departments/international-students/ | SSSC verification date: 5 December 2026. Do not assume the 2027 window is open until YTB announces it."}
];
async function importVerifiedCollection(){
 const button=$("#importVerifiedCollection");
 if(!button)return;
 if(!confirm("Import the six researched scholarship records into the live SSSC catalogue? Existing records with the same title will be skipped."))return;
 button.disabled=true;const original=button.textContent;button.textContent="Importing…";
 let added=0,skipped=0;
 try{
  const current=await api("/admin/listings");
  const existing=new Set((current.items||[]).map(x=>(x.title||"").trim().toLowerCase()));
  for(const item of verifiedStarterCollection){
   const key=item.title.trim().toLowerCase();
   if(existing.has(key)){skipped++;continue;}
   await api("/admin/listings",{method:"POST",body:JSON.stringify(item)});
   existing.add(key);added++;
  }
  notice("Import complete: "+added+" scholarship leads queued for verification, "+skipped+" duplicates skipped. None were automatically published.");
  await loadView("listings");await loadOverview();
 }catch(error){notice("Import stopped after "+added+" successful additions. "+error.message+" Refresh the listings before retrying; existing titles will be skipped.");}
 finally{button.disabled=false;button.textContent=original;}
}
$("#importVerifiedCollection")?.addEventListener("click",importVerifiedCollection);
$("#importVerifiedCollectionOverview")?.addEventListener("click",importVerifiedCollection);
document.addEventListener("submit",async e=>{
 const form=e.target.closest(".verification-form");if(!form)return;e.preventDefault();
 const data=new FormData(form),checks={official_source:data.get("official_source")==="on",eligibility:data.get("eligibility")==="on",funding:data.get("funding")==="on",deadline:data.get("deadline_checked")==="on",application_link:data.get("application_link")==="on"};
 if(!Object.values(checks).every(Boolean)){notice("Please complete all five verification checks before publishing.");return;}
 const payload={status:"published",source_url:data.get("source_url"),eligibility_summary:data.get("eligibility_summary"),funding_type:data.get("funding_type"),funding_details:data.get("funding_details"),application_status:data.get("application_status"),deadline:data.get("deadline")||null,application_url:data.get("application_url")||null,verification_notes:data.get("verification_notes"),verification_checks:checks};
 const button=form.querySelector('button[type="submit"]');button.disabled=true;button.textContent="Verifying…";
 try{await api("/admin/listings/"+form.dataset.listingId,{method:"PATCH",body:JSON.stringify(payload)});notice("Verification saved and scholarship published.");await loadView("listings");await loadOverview();}
 catch(error){notice("Could not publish: "+error.message);button.disabled=false;button.textContent="Complete verification & publish";}
});
document.addEventListener("click",async e=>{
 const button=e.target.closest("[data-reject-listing]");if(!button)return;
 const reason=prompt("Why is this scholarship lead being rejected? This note will be saved in the review record.");
 if(reason===null)return;
 button.disabled=true;
 try{await api("/admin/listings/"+button.dataset.rejectListing,{method:"PATCH",body:JSON.stringify({status:"rejected",verification_notes:reason})});notice("Scholarship lead rejected and recorded.");await loadView("listings");await loadOverview();}
 catch(error){notice("Could not reject lead: "+error.message);button.disabled=false;}
});

if(token)boot();