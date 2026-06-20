const apiBaseUrl = 'http://localhost:8080/api/v1';

// Current logged-in user, resolved from the session via /auth/me.
let currentUser = null;

// include credentials so the session cookie is sent on every API call
const fetchOpts = { credentials: 'include' };

async function findBookinfo() {
    const isbn = document.forms.inputISBN.isbn.value;
    const url = apiBaseUrl + '/book/' + isbn;
    const bookinfo = await fetch(url, fetchOpts).then(response => response.json());

    document.getElementById('booktitle').textContent = bookinfo['title'];
    document.getElementById('bookisbn').textContent = bookinfo['isbn'];
    document.getElementById('bookedition').textContent = bookinfo['edition'];
}

async function updateReadingStatus() {
    if (!currentUser) {
        alert('記録するにはログインしてください');
        return;
    }
    const status = document.forms.updateStatus.status.value;
    const isbn = document.getElementById('bookisbn').textContent;
    // username comes from the session on the server, not the request body
    const data = await fetch(apiBaseUrl + '/record', {
        ...fetchOpts,
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ isbn: isbn, status: status })
    }).then(response => response.json());
    console.log(data);
    document.getElementById('status').textContent = status;
}

async function fetchReadingStatus() {
    if (!currentUser) {
        document.getElementById('status').textContent = '（ログインで表示）';
        return;
    }
    const isbn = document.forms.inputISBN.isbn.value;
    const url = apiBaseUrl + '/user/' + currentUser + '/' + isbn;
    const responseData = await fetch(url, fetchOpts).then(response => response.json());

    let status = (responseData && responseData['status']) || 'unread';
    document.getElementById('status').textContent = status;
    console.log(responseData);
}

function handleOnClick() {
    Promise.all([findBookinfo(), fetchReadingStatus()]).then((values) => { console.log(values) });
}

// --- auth ---
function renderAuth() {
    const loggedIn = !!currentUser;
    document.getElementById('loginForm').style.display = loggedIn ? 'none' : 'block';
    document.getElementById('currentUser').style.display = loggedIn ? 'block' : 'none';
    if (loggedIn) {
        document.getElementById('currentUsername').textContent = currentUser;
    }
}

async function refreshAuth() {
    const res = await fetch(apiBaseUrl + '/auth/me', fetchOpts);
    currentUser = res.ok ? (await res.json())['username'] : null;
    renderAuth();
}

async function login() {
    const username = document.forms.login.username.value;
    const password = document.forms.login.password.value;
    const res = await fetch(apiBaseUrl + '/auth/login', {
        ...fetchOpts,
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    });
    if (res.ok) {
        await refreshAuth();
        document.getElementById('authMessage').textContent = '';
    } else {
        document.getElementById('authMessage').textContent = 'ログインに失敗しました';
    }
}

async function register() {
    const username = document.forms.login.username.value;
    const password = document.forms.login.password.value;
    const res = await fetch(apiBaseUrl + '/auth/register', {
        ...fetchOpts,
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    });
    const data = await res.json();
    document.getElementById('authMessage').textContent =
        res.ok ? '登録しました。ログインしてください' : ('登録失敗: ' + (data.error || ''));
}

async function logout() {
    await fetch(apiBaseUrl + '/auth/logout', { ...fetchOpts, method: 'POST' });
    currentUser = null;
    renderAuth();
}

// On load: resolve auth state, then (if arriving from the camera page with
// /?isbn=...) prefill and run the lookup.
window.addEventListener('DOMContentLoaded', async () => {
    await refreshAuth();
    const isbn = new URLSearchParams(window.location.search).get('isbn');
    if (isbn) {
        document.forms.inputISBN.isbn.value = isbn;
        handleOnClick();
    }
});
