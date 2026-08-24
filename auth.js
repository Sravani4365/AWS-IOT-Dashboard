// Simple authentication helper
// Save this as auth.js in the same folder

function getCurrentUser() {
  try {
    const user = localStorage.getItem('currentUser');
    return user ? JSON.parse(user) : null;
  } catch (e) {
    return null;
  }
}

function login(email, password) {
  // Simple validation - in real app, this would call your backend
  if (!email || !password) {
    throw new Error('Email and password required');
  }
  
  // Mock login - accept any valid email/password
  if (email.includes('@') && password.length >= 3) {
    const user = {
      email: email,
      name: email.split('@')[0],
      loggedInAt: new Date().toISOString()
    };
    localStorage.setItem('currentUser', JSON.stringify(user));
    return user;
  }
  
  throw new Error('Invalid credentials');
}

function signup(name, email, password) {
  if (!name || !email || !password) {
    throw new Error('All fields required');
  }
  
  if (password.length < 6) {
    throw new Error('Password must be at least 6 characters');
  }
  
  const user = {
    name: name,
    email: email,
    created: new Date().toISOString()
  };
  
  localStorage.setItem('currentUser', JSON.stringify(user));
  return user;
}

function logout() {
  localStorage.removeItem('currentUser');
  window.location.href = 'login.html';
}

// Make functions globally available
window.getCurrentUser = getCurrentUser;
window.login = login;
window.signup = signup;
window.logout = logout;