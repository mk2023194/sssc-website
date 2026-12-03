const API="https://sssc-api-0nwo.onrender.com/api";
const KEY="sssc_access_token";
let token=sessionStorage.getItem(KEY);
const feed=document.getElementById("communityFeed");
const form=document.getElementById("communityForm");
const guest=document.getElementById("guestJoin");
const esc=value=>String(value??"").replace(/[&<>"']/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
async function request(path,options={}){
 const response=await fetch(API+path,{...options,headers:{"Content-Type":"application/json",...(token?{Authorization:"Bearer "+token}:{})}});
 const data=await response.json().catch(()=>({}));
 if(!response.ok)throw Error(data.error||"The community service is temporarily unavailable.");
 return data;
}
function setMemberView(isMember){
 form.hidden=!isMember;
 guest.hidden=isMember;
}
function formatDate(value){
 if(!value)return "Recently posted";
 const date=new Date(value);
 return Number.isNaN(date.getTime())?"Recently posted":date.toLocaleString();
}
function render(posts){
 feed.innerHTML=posts.length?posts.map(post=>'<article class="community-post"><div class="post-byline">👤 '+esc(post.author?.full_name||"SSSC member")+' · '+esc(formatDate(post.created_at))+'</div><h3>'+esc(post.title)+'</h3><p>'+esc(post.body)+'</p></article>').join(""):'<div class="empty-community"><h3>The community is ready for you.</h3><p>No discussions have been posted yet. Sign up and start the first conversation.</p></div>';
}
async function load(){
 feed.innerHTML='<div class="empty-community">Loading community discussions…</div>';
 try{const data=await request("/community/posts");render(Array.isArray(data.posts)?data.posts:[]);}
 catch(error){feed.innerHTML='<div class="empty-community">'+esc(error.message)+'<br><button class="btn btn-outline" type="button" id="retryCommunity">Try again</button></div>';document.getElementById("retryCommunity")?.addEventListener("click",load);}
}
async function validateSession(){
 if(!token){setMemberView(false);return;}
 try{await request("/auth/me");setMemberView(true);}
 catch{sessionStorage.removeItem(KEY);token=null;setMemberView(false);}
}
form.addEventListener("submit",async event=>{
 event.preventDefault();
 const feedback=document.getElementById("communityFeedback");
 const fields=new FormData(form);
 const button=form.querySelector("button");
 button.disabled=true;feedback.textContent="Publishing…";
 try{
  await request("/community/posts",{method:"POST",body:JSON.stringify({title:fields.get("title"),body:fields.get("body")})});
  form.reset();feedback.textContent="Your discussion has been published.";await load();
 }catch(error){
  feedback.textContent=error.message;
  if(/unauthorized|token|login/i.test(error.message)){sessionStorage.removeItem(KEY);token=null;setMemberView(false);}
 }finally{button.disabled=false;}
});
document.getElementById("year").textContent=new Date().getFullYear();
const toggle=document.getElementById("menuToggle");
const nav=document.getElementById("mainNav");
toggle.addEventListener("click",()=>{
 const open=nav.classList.toggle("open");
 toggle.setAttribute("aria-expanded",String(open));toggle.setAttribute("aria-label",open?"Close navigation":"Open navigation");toggle.textContent=open?"×":"☰";
});
nav.querySelectorAll("a").forEach(link=>link.addEventListener("click",()=>{
 nav.classList.remove("open");toggle.setAttribute("aria-expanded","false");toggle.setAttribute("aria-label","Open navigation");toggle.textContent="☰";
}));
(async()=>{await validateSession();await load();})();