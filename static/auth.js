/**
 * Login / Sign up — redirect to dashboard on success.
 */

function $(id) {
  return document.getElementById(id);
}

const API = {
  login: (body) => fetch('/api/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json()),
  signup: (body) => fetch('/api/signup', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json()),
};

// Tabs
document.querySelectorAll('.auth-tab').forEach(btn => {
  btn.addEventListener('click', () => {
    const tab = btn.dataset.tab;
    document.querySelectorAll('.auth-tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.auth-card').forEach(c => c.classList.remove('active'));
    btn.classList.add('active');
    $(tab + '-section').classList.add('active');
    $('login-error').textContent = '';
    $('signup-error').textContent = '';
  });
});

// Login
$('login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const err = $('login-error');
  err.textContent = '';
  const res = await API.login({
    email: $('login-email').value.trim(),
    password: $('login-password').value,
  });
  if (res.success) {
    window.location.href = '/dashboard';
  } else {
    err.textContent = res.message || 'Login failed.';
    err.classList.add('auth-error-visible');
  }
});

// Sign up
$('signup-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const err = $('signup-error');
  err.textContent = '';
  const res = await API.signup({
    name: $('signup-name').value.trim(),
    email: $('signup-email').value.trim().toLowerCase(),
    password: $('signup-password').value,
  });
  if (res.success) {
    window.location.href = '/dashboard';
  } else {
    err.textContent = res.message || 'Sign up failed.';
    err.classList.add('auth-error-visible');
  }
});
