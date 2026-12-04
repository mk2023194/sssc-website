const API_BASE_URL="https://sssc-api-0nwo.onrender.com/api";
const form=document.getElementById("resetForm"),feedback=document.getElementById("resetFeedback"),button=form.querySelector('button[type="submit"]');
const token=new URLSearchParams(window.location.search).get("token")||"";
if(!token){feedback.textContent="This reset link is missing its security token. Please request a new link.";button.disabled=true;}
form.addEventListener("submit",async event=>{
 event.preventDefault();feedback.textContent="";feedback.classList.remove("success");
 const fields=new FormData(form),password=String(fields.get("password")||""),confirm=String(fields.get("confirm_password")||"");
 if(password!==confirm){feedback.textContent="The passwords do not match.";return;}
 if(password.length<10){feedback.textContent="Your password must contain at least 10 characters.";return;}
 button.disabled=true;button.textContent="Updating password…";
 try{
  const response=await fetch(API_BASE_URL+"/auth/reset-password",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({token,new_password:password})});
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.error||"Unable to reset your password. Request a new link.");
  feedback.classList.add("success");feedback.textContent=data.message+" Redirecting to login…";form.reset();
  setTimeout(()=>window.location.assign("login.html"),1800);
 }catch(error){feedback.textContent=error.message;button.disabled=false;button.innerHTML='Reset password <span>→</span>';}
});