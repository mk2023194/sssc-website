const API_BASE_URL="https://sssc-api-0nwo.onrender.com/api";
const TOKEN_KEY="sssc_access_token";
const form=document.getElementById("loginForm");
const feedback=document.getElementById("loginFeedback");
const button=form.querySelector('button[type="submit"]');
form.addEventListener("submit",async event=>{
  event.preventDefault();
  feedback.classList.remove("success");
  feedback.textContent="";
  const fields=new FormData(form);
  const email=String(fields.get("email")||"").trim().toLowerCase();
  const password=String(fields.get("password")||"");
  button.disabled=true;
  button.innerHTML="Signing in…";
  try{
    const response=await fetch(API_BASE_URL+"/auth/login",{
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({email,password})
    });
    const data=await response.json().catch(()=>({}));
    if(!response.ok)throw new Error(data.error||data.message||"Unable to sign in. Please check your details and try again.");
    if(!data.access_token)throw new Error("The server did not return a login token. Please contact SSSC support.");
    sessionStorage.setItem(TOKEN_KEY,data.access_token);
    feedback.classList.add("success");
    feedback.textContent="Login successful. Opening your member area…";
    window.location.assign("student.html");
  }catch(error){
    feedback.textContent=error.message;
    button.disabled=false;
    button.innerHTML='Log in to your account <span>→</span>';
  }
});