/**
 * 个人中心页脚本
 * 支持 mock / backend 两种模式
 */
window.onload = function () {
    updateUserInfo();
};

// 更新用户信息
async function updateUserInfo() {
    const currentUser = DataStore.getCurrentUser();
    if (currentUser) {
        document.getElementById('username').textContent = currentUser;
        document.getElementById('userRole').textContent = localStorage.getItem('currentUserRole') === 'admin' ? '管理员' : '普通用户';
        document.getElementById('loginBtn').classList.add('hidden');
        document.getElementById('logoutSection').classList.remove('hidden');

        if (localStorage.getItem('currentUserRole') === 'admin') {
            document.getElementById('adminSection').classList.remove('hidden');
        }

        // 获取统计数据
        const result = await API.getCheckinStats(currentUser);
        if (result.success) {
            document.getElementById('statDays').textContent = result.data.totalDays;
            document.getElementById('statCheckins').textContent = result.data.totalCheckins;
        }
    }
}

// 跳转到登录页
function goToLogin() {
    Utils.goToLogin();
}

// 跳转到个人信息
function goToUserInfo() {
    if (!checkLogin()) return;
    Utils.navigateTo('userinfo/userinfo.html');
}

// 跳转到方案
function goToScheme() {
    if (!checkLogin()) return;
    Utils.navigateTo('scheme/scheme.html');
}

// 跳转到打卡
function goToCheckin() {
    if (!checkLogin()) return;
    Utils.navigateTo('lifeadvice/lifeadvice.html');
}

// 跳转到AI
function goToAI() {
    if (!checkLogin()) return;
    Utils.navigateTo('ai/aiStart.html');
}

// 检查登录
function checkLogin() {
    const user = DataStore.getCurrentUser();
    if (!user) {
        Utils.showToast('请先登录');
        setTimeout(() => goToLogin(), 1000);
        return false;
    }
    return true;
}

// 退出登录
function logout() {
    if (confirm('确定要退出登录吗？')) {
        DataStore.logout();
        localStorage.removeItem('currentUserRole');
        Utils.showToast('已退出登录');
        setTimeout(() => { location.reload(); }, 1000);
    }
}

// 显示帮助
function showHelp() {
    document.getElementById('helpModal').classList.remove('hidden');
}

function closeHelp() {
    document.getElementById('helpModal').classList.add('hidden');
}

// 显示管理面板
function showAdminPanel() {
    if (!checkLogin()) return;
    Utils.navigateTo('admin/admin.html');
}

// 跳转到数据统计看板
function goToStats() {
    if (!checkLogin()) return;
    Utils.navigateTo('stats/stats.html?v=2');
}
