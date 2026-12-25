const configuredBasePath = document.querySelector('meta[name="app-base-path"]')?.content || "";
const appBasePath = configuredBasePath || (
  window.location.pathname === "/backend" || window.location.pathname.startsWith("/backend/")
    ? "/backend"
    : ""
);
const appPath = (path) => `${appBasePath}${path}`;
const isSignup = window.location.pathname.endsWith("/signup");
const nameField = document.getElementById("nameField");
const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");
const confirmField = document.getElementById("confirmField");
const confirmInput = document.getElementById("confirmPassword");
const strengthWrap = document.getElementById("strengthWrap");
const strengthTrack = document.getElementById("strengthTrack");
const strengthText = document.getElementById("strengthText");
const loginOptions = document.getElementById("loginOptions");
const resetNotice = document.getElementById("resetNotice");
const form = document.getElementById("authForm");
const message = document.getElementById("formMessage");
const submitButton = document.getElementById("submitButton");
let submitting = false;

if (isSignup) {
  nameField.hidden = false;
  nameInput.required = true;
  confirmField.hidden = false;
  confirmInput.required = true;
  strengthWrap.hidden = false;
  loginOptions.hidden = true;
  resetNotice.hidden = true;
  passwordInput.autocomplete = "new-password";
  passwordInput.minLength = 10;
  document.getElementById("authEyebrow").textContent = "Create your account";
  document.getElementById("authTitle").textContent = "Create Your Account";
  document.getElementById("authDescription").textContent = "Start preparing for your next interview with AI.";
  submitButton.textContent = "Create Account";
  document.getElementById("accountSwitch").innerHTML =
    `Already have an account? <a href="${appPath("/login")}">Log in</a>`;
  document.title = "AI Interviewer — Create Account";
} else {
  document.getElementById("authEyebrow").textContent = "Welcome back";
  document.getElementById("authTitle").textContent = "Welcome Back!";
  document.getElementById("authDescription").textContent =
    "Continue your journey towards interview success.";
  submitButton.textContent = "Log in";
  document.title = "AI Interviewer — Log In";
}

document.querySelectorAll("[data-toggle-password]").forEach((button) => {
  button.addEventListener("click", () => {
    const input = document.getElementById(button.dataset.togglePassword);
    const show = input.type === "password";
    input.type = show ? "text" : "password";
    button.textContent = show ? "Hide" : "Show";
    button.setAttribute("aria-label", show ? "Hide password" : "Show password");
  });
});

document.getElementById("forgotPassword").addEventListener("click", () => {
  resetNotice.hidden = !resetNotice.hidden;
});

function showPasswordStrength(password) {
  const checks = [
    password.length >= 10,
    password.length >= 12,
    /[a-z]/.test(password) && /[A-Z]/.test(password),
    /\d/.test(password),
    /[^A-Za-z0-9]/.test(password),
  ];
  const score = checks.filter(Boolean).length;
  const strength = password.length === 0 ? 0 : score <= 1 ? 1 : score <= 2 ? 2 : score <= 3 ? 3 : 4;
  const names = ["", "Weak", "Fair", "Good", "Strong"];
  strengthTrack.dataset.strength = String(strength);
  strengthText.textContent = password.length
    ? `${names[strength]} password`
    : "Use at least 10 characters.";
}

passwordInput.addEventListener("input", () => showPasswordStrength(passwordInput.value));

function showError(text) {
  message.className = "form-message";
  message.textContent = text;
}

function validationError() {
  if (isSignup && nameInput.value.trim().length < 2) {
    nameInput.focus();
    return "Enter your full name.";
  }
  const email = emailInput.value.trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    emailInput.focus();
    return "Enter a valid email address.";
  }
  if (!passwordInput.value) {
    passwordInput.focus();
    return "Enter your password.";
  }
  if (isSignup && passwordInput.value.length < 10) {
    passwordInput.focus();
    return "Use at least 10 characters for your password.";
  }
  if (isSignup && passwordInput.value !== confirmInput.value) {
    confirmInput.focus();
    return "Your passwords do not match.";
  }
  return "";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (submitting) return;
  message.textContent = "";
  const validationMessage = validationError();
  if (validationMessage) {
    showError(validationMessage);
    return;
  }

  submitting = true;
  submitButton.disabled = true;
  submitButton.textContent = isSignup ? "Creating account..." : "Signing in...";
  const payload = isSignup
    ? {
        name: nameInput.value.trim(),
        email: emailInput.value.trim(),
        password: passwordInput.value,
        confirm_password: confirmInput.value,
      }
    : {
        email: emailInput.value.trim(),
        password: passwordInput.value,
        remember_me: document.getElementById("rememberMe").checked,
      };

  try {
    const response = await fetch(appPath(isSignup ? "/api/auth/signup" : "/api/auth/login"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    let data = {};
    try {
      data = await response.json();
    } catch {
      data = {};
    }
    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((item) => item.msg).join(" ")
        : data.detail;
      throw new Error(detail || "Unable to authenticate. Please try again.");
    }
    message.className = "form-message success";
    message.textContent = isSignup ? "Account created. Opening your dashboard..." : "Login successful. Opening your dashboard...";
    window.location.assign(appPath("/dashboard"));
  } catch (error) {
    showError(error.message || "Unable to connect. Check your connection and try again.");
    submitting = false;
    submitButton.disabled = false;
    submitButton.textContent = isSignup ? "Create Account" : "Log in";
  }
});
