const API_BASE_URL="https://sssc-api-0nwo.onrender.com/api";
const form=document.getElementById("forgotForm");
const feedback=document.getElementById("forgotFeedback");
const button=form.querySelector('button[type="submit"]');
form.addEventListener("submit",async event=>{
 event.preventDefault();button.disabled=true;button.textContent="Sending…";feedback.textContent="";
 try{
  const email=String(new FormData(form).get("email")||"").trim().toLowerCase();
  const response=await fetch(API_BASE_URL+"/auth/forgot-password",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email})});
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.error||"We could not process your request. Please try again.");
  feedback.classList.add("success");feedback.textContent=data.message||"If an account exists for that email, password-reset instructions have been sent.";
 }catch(error){feedback.textContent=error.message;}
 finally{button.disabled=false;button.innerHTML='Send reset link <span>→</span>';}
});