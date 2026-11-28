/**
 * 主入口脚本 - 底部导航切换
 */
window.onload = function () {
    // 导航栏点击处理
    document.querySelectorAll('.tab-bar a').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();

            // 移除所有active样式
            document.querySelectorAll('.tab-bar a').forEach(el => {
                el.classList.remove('active', 'text-primary');
                el.classList.add('text-gray-500');
            });

            // 添加当前active样式
            link.classList.add('active', 'text-primary');
            link.classList.remove('text-gray-500');

            const targetPage = link.getAttribute('data-target');
            document.querySelector('iframe').src = window.BASE_URL + targetPage;
        });
    });
};

// 通用工具函数
const Utils = {
    // 显示Toast提示
    showToast(message, duration = 2000) {
        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.textContent = message;
        document.body.appendChild(toast);
        setTimeout(() => {
            toast.remove();
        }, duration);
    },

    // 格式化日期
    formatDate(date) {
        const d = new Date(date);
        const year = d.getFullYear();
        const month = String(d.getMonth() + 1).padStart(2, '0');
        const day = String(d.getDate()).padStart(2, '0');
        return `${year}-${month}-${day}`;
    },

    // 获取今天日期
    getToday() {
        return this.formatDate(new Date());
    },

    // 返回上一页（带兜底，history为空或返回无效时跳首页）
    goBack() {
        const currentUrl = window.location.href;
        if (window.history.length > 1) {
            window.history.back();
            // 500ms后检查页面是否变化，如果没变化说明history无效，跳首页
            setTimeout(() => {
                if (window.location.href === currentUrl) {
                    this.navigateTo('main/main.html');
                }
            }, 500);
        } else {
            this.navigateTo('main/main.html');
        }
    },

    // 检查登录状态
    checkLogin() {
        const user = DataStore.getCurrentUser();
        if (!user) {
            this.showToast('请先登录');
            setTimeout(() => {
                this.goToLogin();
            }, 1000);
            return false;
        }
        return true;
    },

    // 跳转到页面（在iframe中）
    navigateTo(url) {
        // url 是相对于根目录的路径，如 'main/main.html'
        // iframe里的页面直接自己跳转，用PAGE_PREFIX拼相对路径
        const prefix = window.PAGE_PREFIX || '';
        window.location.href = prefix + url;
    },

    // 跳转到登录页
    goToLogin() {
        const prefix = window.PAGE_PREFIX || '';
        try {
            if (window.top !== window.self) {
                window.top.location.href = prefix + 'login.html';
            } else {
                window.location.href = prefix + 'login.html';
            }
        } catch (e) {
            window.location.href = prefix + 'login.html';
        }
    }
};
