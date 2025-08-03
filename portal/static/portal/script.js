document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;

            const res = await fetch('/api/login/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({ username, password })
            });

            if (res.ok) {
                window.location.href = '/api/dashboard/';
            } else {
                document.getElementById('error').innerText = 'Invalid credentials';
            }
        });
    }

    const studentTable = document.getElementById('student-table');
    if (studentTable) loadStudents();

    document.getElementById('add-btn')?.addEventListener('click', () => {
        document.getElementById('modal').classList.remove('hidden');
    });

    document.getElementById('add-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const name = document.getElementById('add-name').value;
        const subject = document.getElementById('add-subject').value;
        const marks = parseInt(document.getElementById('add-marks').value);

        const res = await fetch('/api/students/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ name, subject, marks })
        });

        if (res.ok) {
            closeModal();
            loadStudents();
        } else {
            alert('Failed to add student');
        }
    });
});

function logout() {
    document.cookie = "session_token=; Max-Age=0; path=/;";
    window.location.href = "/";
}

function closeModal() {
    document.getElementById('modal').classList.add('hidden');
}

async function loadStudents() {
    const res = await fetch('/api/students/', { credentials: 'include' });
    const data = await res.json();
    const tbody = document.querySelector('tbody');
    tbody.innerHTML = '';

    data.forEach(student => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${student.name}</td>
            <td>${student.subject}</td>
            <td><input type="number" value="${student.marks}" min="0" max="100" /></td>
            <td>
                <button onclick="updateMarks(${student.id}, this)">Edit</button>
                <button onclick="deleteStudent(${student.id})">Delete</button>
            </td>`;
        tbody.appendChild(row);
    });
}

async function updateMarks(id, btn) {
    const row = btn.closest('tr');
    const marks = row.querySelector('input').value;
    const res = await fetch(`/api/students/${id}/`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ marks })
    });
    if (!res.ok) alert('Failed to update');
}

async function deleteStudent(id) {
    if (!confirm('Are you sure?')) return;
    const res = await fetch(`/api/students/${id}/`, {
        method: 'DELETE',
        credentials: 'include'
    });
    if (res.ok) loadStudents();
}
