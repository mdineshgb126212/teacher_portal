const API_BASE = '/api/';

async function login() {
  const username = document.getElementById('username').value;
  const password = document.getElementById('password').value;

  const res = await fetch(API_BASE + 'login/', {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });

  if (res.ok) {
    document.getElementById('loginSection').style.display = 'none';
    document.getElementById('portalSection').style.display = 'block';
    loadStudents();
  } else {
    document.getElementById('loginError').textContent = 'Login failed.';
  }
}

async function loadStudents() {
  const res = await fetch(API_BASE + 'students/', { credentials: 'include' });
  if (!res.ok) return;
  const students = await res.json();
  const tbody = document.getElementById('studentTableBody');
  tbody.innerHTML = '';
  students.forEach(s => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td>${s.name}</td>
      <td>${s.subject}</td>
      <td><input type="number" value="${s.marks}" onchange="updateMarks(${s.id}, this.value)"></td>
      <td><button onclick="deleteStudent(${s.id})">Delete</button></td>
    `;
    tbody.appendChild(row);
  });
}

async function addStudent() {
  const name = document.getElementById('addName').value;
  const subject = document.getElementById('addSubject').value;
  const marks = parseInt(document.getElementById('addMarks').value);

  const res = await fetch(API_BASE + 'students/', {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, subject, marks })
  });

  if (res.ok) {
    closeModal();
    loadStudents();
  } else {
    const data = await res.json();
    document.getElementById('addError').textContent = data.error || 'Invalid input.';
  }
}

async function updateMarks(id, marks) {
  const res = await fetch(API_BASE + `students/${id}/`, {
    method: 'PUT',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ marks })
  });

  if (!res.ok) {
    alert('Invalid marks');
    loadStudents(); // Reset
  }
}

async function deleteStudent(id) {
  if (!confirm('Delete student?')) return;
  const res = await fetch(API_BASE + `students/${id}/`, {
    method: 'DELETE',
    credentials: 'include'
  });
  if (res.ok) loadStudents();
}

function showAddModal() {
  document.getElementById('overlay').style.display = 'block';
  document.getElementById('addModal').style.display = 'block';
}

function closeModal() {
  document.getElementById('overlay').style.display = 'none';
  document.getElementById('addModal').style.display = 'none';
  document.getElementById('addError').textContent = '';
}
