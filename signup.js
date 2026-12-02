const API_BASE_URL = "https://sssc-api-0nwo.onrender.com/api";
const form = document.getElementById("signupForm");
const feedback = document.getElementById("signupFeedback");
const submitButton = form.querySelector('button[type="submit"]');

form.addEventListener("submit", async event => {
  event.preventDefault();
  feedback.classList.remove("success");
  feedback.textContent = "";

  const fields = new FormData(form);
  const full_name = String(fields.get("full_name") || "").trim();
  const email = String(fields.get("email") || "").trim().toLowerCase();
  const country = String(fields.get("country") || "").trim();
  const password = String(fields.get("password") || "");
  const confirmPassword = String(fields.get("confirm_password") || "");

  if (full_name.length < 2) {
    feedback.textContent = "Please enter your full name.";
    return;
  }
  if (!country) {
    feedback.textContent = "Please select your country or location.";
    return;
  }
  if (password.length < 10) {
    feedback.textContent = "Your password must contain at least 10 characters.";
    return;
  }
  if (password !== confirmPassword) {
    feedback.textContent = "The passwords do not match. Please try again.";
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Creating your account…";
  try {
    const response = await fetch(API_BASE_URL + "/auth/register", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({full_name,email,country,password})
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || "We could not create your account. Please try again.");
    form.reset();
    feedback.classList.add("success");
    feedback.textContent = "Your SSSC student account has been created successfully. You can now log in.";
    submitButton.textContent = "Account created ✓";
    submitButton.disabled = true;
    const prompt = document.querySelector(".signin-prompt");
    prompt.innerHTML = 'Your account is ready. <a href="student.html">Log in to your dashboard →</a>';
  } catch (error) {
    feedback.textContent = error.message;
    submitButton.disabled = false;
    submitButton.textContent = "Create my SSSC account →";
  }
});