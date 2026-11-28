/**
 * 登录注册页脚本
 * 支持 mock / backend 两种模式
 */

// 切换标签
function switchTab(tab) {
    const loginTab = document.getElementById('loginTab');
    const registerTab = document.getElementById('registerTab');
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');

    if (tab === 'login') {
        loginTab.classList.add('text-blue-600', 'border-blue-600');
        loginTab.classList.remove('text-gray-500', 'border-transparent');
        registerTab.classList.remove('text-blue-600', 'border-blue-600');
        registerTab.classList.add('text-gray-500', 'border-transparent');
        loginForm.classList.remove('hidden');
        registerForm.classList.add('hidden');
    } else {
        registerTab.classList.add('text-blue-600', 'border-blue-600');
        registerTab.classList.remove('text-gray-500', 'border-transparent');
        loginTab.classList.remove('text-blue-600', 'border-blue-600');
        loginTab.classList.add('text-gray-500', 'border-transparent');
        registerForm.classList.remove('hidden');
        loginForm.classList.add('hidden');
    }
}

// 登录
async function doLogin() {
    const username = document.getElementById('loginUsername').value.trim();
    const password = document.getElementById('loginPassword').value;

    if (!username) { Utils.showToast('请输入用户名'); return; }
    if (!password) { Utils.showToast('请输入密码'); return; }

    const result = await API.login(username, password);
    if (result.success) {
        localStorage.setItem('currentUser', result.data.username);
        localStorage.setItem('da_current_user', result.data.username);
        localStorage.setItem('currentUserRole', result.data.role || 'user');
        Utils.showToast('登录成功！');
        setTimeout(() => { window.location.href = 'index.html'; }, 500);
    } else {
        Utils.showToast(result.error || '登录失败');
    }
}

// 注册
async function doRegister() {
    const username = document.getElementById('regUsername').value.trim();
    const password = document.getElementById('regPassword').value;
    const confirmPassword = document.getElementById('regConfirmPassword').value;

    if (!username) { Utils.showToast('请输入用户名'); return; }
    if (username.length < 2) { Utils.showToast('用户名至少2个字符'); return; }
    if (!password) { Utils.showToast('请输入密码'); return; }
    if (password.length < 6) { Utils.showToast('密码至少6个字符'); return; }
    if (password !== confirmPassword) { Utils.showToast('两次输入的密码不一致'); return; }

    const result = await API.register(username, password);
    if (result.success) {
        Utils.showToast('注册成功！请登录');
        switchTab('login');
        document.getElementById('loginUsername').value = username;
    } else {
        Utils.showToast(result.error || '注册失败');
    }
}

// 返回首页
function goBack() {
    window.location.href = 'index.html';
}

// 回车登录
document.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        const activeId = document.activeElement.id;
        if (activeId === 'loginUsername' || activeId === 'loginPassword') {
            doLogin();
        } else if (activeId === 'regUsername' || activeId === 'regPassword' || activeId === 'regConfirmPassword') {
            doRegister();
        }
    }
});
