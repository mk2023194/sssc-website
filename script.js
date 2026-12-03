const API_BASE_URL = "https://sssc-api-0nwo.onrender.com/api";
const menuToggle = document.getElementById("menuToggle");
const mainNav = document.getElementById("mainNav");
const toast = document.getElementById("toast");
const TOKEN_KEY = "sssc_access_token";
const getToken = () => sessionStorage.getItem(TOKEN_KEY);
const showToast = message => { if (!toast) return; toast.textContent = message; toast.classList.add("show"); clearTimeout(showToast.timer); showToast.timer = setTimeout(() => toast.classList.remove("show"), 3000); };
const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function api(path, options = {}) {
  const response = await fetch(API_BASE_URL + path, {
    ...options,
    headers: {"Content-Type":"application/json", ...(getToken() ? {Authorization:"Bearer " + getToken()} : {}), ...(options.headers || {})}
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "The SSSC service is temporarily unavailable.");
  return data;
}
if (menuToggle && mainNav) menuToggle.addEventListener("click", () => {
  const open = mainNav.classList.toggle("open");
  menuToggle.setAttribute("aria-expanded", String(open));
  menuToggle.textContent = open ? "×" : "☰";
});
document.querySelectorAll(".main-nav a").forEach(a => a.addEventListener("click", () => {
  mainNav?.classList.remove("open"); menuToggle?.setAttribute("aria-expanded","false");
  if (menuToggle) menuToggle.textContent = "☰";
}));
// Close the mobile navigation when visitors tap outside it or press Escape.
document.addEventListener("click", event => {
  if (!mainNav?.classList.contains("open")) return;
  if (mainNav.contains(event.target) || menuToggle?.contains(event.target)) return;
  mainNav.classList.remove("open");
  menuToggle?.setAttribute("aria-expanded", "false");
  if (menuToggle) menuToggle.textContent = "☰";
});
document.addEventListener("keydown", event => {
  if (event.key !== "Escape" || !mainNav?.classList.contains("open")) return;
  mainNav.classList.remove("open");
  menuToggle?.setAttribute("aria-expanded", "false");
  if (menuToggle) menuToggle.textContent = "☰";
});
document.querySelectorAll("[data-modal]").forEach(button => button.addEventListener("click", () => {
  const modal = document.getElementById(button.dataset.modal);
  modal?.classList.add("open"); document.body.style.overflow = "hidden";
  const input = modal?.querySelector("input"); if (input) input.focus();
}));
function closeModal(modal) { modal.classList.remove("open"); document.body.style.overflow = ""; }
document.querySelectorAll(".modal-backdrop").forEach(modal => {
  modal.querySelector(".modal-close")?.addEventListener("click", () => closeModal(modal));
  modal.addEventListener("click", e => { if (e.target === modal) closeModal(modal); });
});
document.addEventListener("keydown", e => { if (e.key === "Escape") document.querySelectorAll(".modal-backdrop.open").forEach(closeModal); });

const loginForm = document.querySelector("#loginModal form");
if (loginForm) {
  loginForm.addEventListener("submit", async e => {
    e.preventDefault();
    const feedback = loginForm.querySelector(".form-feedback");
    const inputs = loginForm.querySelectorAll("input");
    try {
      feedback.textContent = "Signing in…";
      const data = await api("/auth/login", {method:"POST",body:JSON.stringify({email:inputs[0].value,password:inputs[1].value})});
      sessionStorage.setItem(TOKEN_KEY,data.access_token);
      feedback.textContent = "Welcome back, " + data.user.full_name + ".";
      showToast("You are signed in.");
      setTimeout(() => closeModal(document.getElementById("loginModal")), 700);
      updateHeaderForSession(data.user);
    } catch (error) { feedback.textContent = error.message; }
  });
}
const joinForm = document.querySelector("#joinModal form");
if (joinForm) {
  const passwordLabel = document.createElement("label");
  passwordLabel.innerHTML = 'Create password<input type="password" name="password" minlength="10" autocomplete="new-password" placeholder="At least 10 characters" required>';
  joinForm.querySelector("button").before(passwordLabel);
  joinForm.addEventListener("submit", async e => {
    e.preventDefault();
    const feedback = joinForm.querySelector(".form-feedback");
    const fields = joinForm.querySelectorAll("input,select");
    try {
      feedback.textContent = "Creating your student account…";
      const data = await api("/auth/register", {method:"POST",body:JSON.stringify({
        full_name:fields[0].value,email:fields[1].value,country:fields[2].value,password:joinForm.elements.password.value
      })});
      sessionStorage.setItem(TOKEN_KEY,data.access_token);
      feedback.textContent = "Your SSSC account has been created. Welcome!";
      showToast("Welcome to SSSC, " + data.user.full_name + ".");
      updateHeaderForSession(data.user);
      setTimeout(() => closeModal(document.getElementById("joinModal")), 900);
      joinForm.reset();
    } catch (error) { feedback.textContent = error.message; }
  });
}
function updateHeaderForSession(user) {
  const actions = document.querySelector(".header-actions");
  if (actions) actions.innerHTML = '<span style="color:#fff;font-size:12px">Welcome, '+escapeHTML(user.full_name)+'</span><button class="btn btn-outline btn-small" id="signOutButton">Log out</button>';
  document.getElementById("signOutButton")?.addEventListener("click", () => {sessionStorage.removeItem(TOKEN_KEY);location.reload();});
}
async function restoreSession() {
  if (!getToken()) return;
  try { const data = await api("/auth/me"); updateHeaderForSession(data.user); }
  catch { sessionStorage.removeItem(TOKEN_KEY); }
}

function addLiveSections() {
  const main = document.querySelector("main");
  if (!main || document.getElementById("liveCommunity")) return;
  const section = (id,title,kicker) => { const el=document.createElement("section");el.className="content-section";el.id=id;el.innerHTML='<div class="section-kicker">'+kicker+'</div><h2>'+title+'</h2><div class="four-grid" id="'+id+'Grid"><p class="section-lead">Loading from the SSSC platform…</p></div>';return el; };
  const community=section("liveCommunity","Connect with fellow students","STUDENT COMMUNITY");
  community.innerHTML += '<form id="postForm" style="max-width:800px;margin:25px auto;display:grid;gap:12px;text-align:left"><label>Start a discussion<input name="title" required maxlength="180" placeholder="What would you like to discuss?" style="display:block;width:100%;padding:13px;border:1px solid #dce3eb;border-radius:8px;margin-top:7px"></label><label>Your message<textarea name="body" required rows="3" placeholder="Share your thoughts…" style="display:block;width:100%;padding:13px;border:1px solid #dce3eb;border-radius:8px;margin-top:7px"></textarea></label><button class="btn btn-gold" type="submit">Publish discussion</button><p class="form-feedback" aria-live="polite"></p></form><div class="four-grid" id="communityPosts"></div>';
  const scholarships=section("liveScholarships","Scholarships and funding","OPPORTUNITIES FOR STUDENTS");
  const opportunities=section("liveOpportunities","Internships and opportunities","CAREER & DEVELOPMENT");
  const events=section("liveEvents","Upcoming SSSC events","COMMUNITY CALENDAR");
  const contact= document.getElementById("contact");
  main.insertBefore(community,contact);main.insertBefore(scholarships,contact);main.insertBefore(opportunities,contact);main.insertBefore(events,contact);
  document.getElementById("postForm").addEventListener("submit",async e=>{e.preventDefault();const feedback=e.currentTarget.querySelector(".form-feedback");if(!getToken()){feedback.textContent="Please log in before publishing a discussion.";document.querySelector('[data-modal="loginModal"]')?.click();return;}const form=new FormData(e.currentTarget);try{await api("/community/posts",{method:"POST",body:JSON.stringify({title:form.get("title"),body:form.get("body")})});e.currentTarget.reset();feedback.textContent="Your discussion has been published.";loadCommunity();}catch(error){feedback.textContent=error.message;}});
}
function card(title,meta,description,link,label) {
  return '<article class="info-card"><h3>'+escapeHTML(title)+'</h3><p><strong>'+escapeHTML(meta||"")+'</strong></p><p>'+escapeHTML(description||"")+'</p>'+(link?'<p><a class="btn btn-gold" href="'+escapeHTML(link)+'" target="_blank" rel="noopener noreferrer">'+escapeHTML(label||"Learn more")+'</a></p>':"")+'</article>';
}
async function loadCatalog(path,target,key) {
  const grid=document.getElementById(target);if(!grid)return;
  try {const data=await api(path);const rows=data[key]||[];grid.innerHTML=rows.length?rows.map(x=>card(x.title,x.organization||x.country||"",x.description,x.application_url,"Apply / View")).join(""):'<p class="section-lead">No published items yet. Please check back soon.</p>';}
  catch(error){grid.innerHTML='<p class="section-lead">This section will be available when the SSSC API is online. ('+escapeHTML(error.message)+')</p>';}
}
async function loadCommunity() {
  const grid=document.getElementById("communityPosts");if(!grid)return;
  try{const data=await api("/community/posts");grid.innerHTML=data.posts.length?data.posts.map(x=>card(x.title,x.author?.full_name||"SSSC member",x.body)).join(""):'<p class="section-lead">Be the first to start a discussion.</p>';}
  catch(error){grid.innerHTML='<p class="section-lead">Community discussions will load when the API is online. ('+escapeHTML(error.message)+')</p>';}
}
async function loadEvents() {
  const grid=document.getElementById("liveEventsGrid");if(!grid)return;
  try{const data=await api("/events");grid.innerHTML=data.events.length?data.events.map(x=>card(x.title,new Date(x.event_date).toLocaleString()+" · "+(x.location||"Online"),x.description,x.registration_url,"Register")).join(""):'<p class="section-lead">No events have been published yet.</p>';}
  catch(error){grid.innerHTML='<p class="section-lead">Events will load when the SSSC API is online. ('+escapeHTML(error.message)+')</p>';}
}
async function loadLiveContent(){await Promise.all([loadCatalog("/scholarships","liveScholarshipsGrid","items"),loadCatalog("/opportunities","liveOpportunitiesGrid","items"),loadEvents(),loadCommunity()]);}
const contactCard=document.querySelector(".contact-card");
if(contactCard){
 const contactForm=document.createElement("form");contactForm.id="contactForm";contactForm.style.cssText="display:grid;gap:10px;background:white;padding:20px;border-radius:12px;min-width:min(100%,340px)";
 contactForm.innerHTML='<strong>Send SSSC a message</strong><input name="name" required placeholder="Your name" style="padding:12px;border:1px solid #dce3eb;border-radius:7px"><input name="email" type="email" required placeholder="Your email" style="padding:12px;border:1px solid #dce3eb;border-radius:7px"><input name="subject" placeholder="Subject" style="padding:12px;border:1px solid #dce3eb;border-radius:7px"><textarea name="message" required rows="3" placeholder="Your message" style="padding:12px;border:1px solid #dce3eb;border-radius:7px"></textarea><button class="btn btn-gold">Send message</button><p class="form-feedback" aria-live="polite"></p>';
 contactCard.after(contactForm);
 contactForm.addEventListener("submit",async e=>{e.preventDefault();const f=new FormData(contactForm);const feedback=contactForm.querySelector(".form-feedback");try{await api("/contact",{method:"POST",body:JSON.stringify(Object.fromEntries(f))});contactForm.reset();feedback.textContent="Thank you. Your message has been sent to SSSC."; }catch(error){feedback.textContent=error.message;}});
}
document.getElementById("copyEmail")?.addEventListener("click",async()=>{try{await navigator.clipboard.writeText("info@sssc.org");showToast("Email address copied.");}catch{showToast("Email: info@sssc.org");}});
const year=document.getElementById("year");if(year)year.textContent=new Date().getFullYear();
const sections=document.querySelectorAll("main section[id]"),links=document.querySelectorAll(".nav-link");
if("IntersectionObserver" in window){const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting)links.forEach(link=>link.classList.toggle("active",link.getAttribute("href")==="#"+entry.target.id));}),{rootMargin:"-35% 0px -55% 0px"});sections.forEach(section=>observer.observe(section));}
addLiveSections();restoreSession();loadLiveContent();