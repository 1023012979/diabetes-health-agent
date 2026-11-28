/**
 * AI智能管理平台脚本
 * 仅管理员可访问：概览指标 + AI 咨询记录（可筛选）+ 用户列表
 * 数据来源：/api/admin/* 与 /api/stats/overview
 */
(function () {
    'use strict';

    const API_BASE = (typeof CONFIG !== 'undefined' && CONFIG.backendBase) || 'http://localhost:5000/api';

    // ========== 管理员权限守卫 ==========
    const currentUser = DataStore.getCurrentUser();
    if (!currentUser || localStorage.getItem('currentUserRole') !== 'admin') {
        Utils.showToast('仅管理员可访问该页面');
        setTimeout(() => Utils.navigateTo('mine/mine.html'), 1000);
        return;
    }

    // ========== 工具 ==========
    function setText(id, v) {
        const el = document.getElementById(id);
        if (el) el.textContent = v == null ? '-' : String(v);
    }

    function fmtTime(t) {
        if (!t) return '-';
        const d = new Date(t);
        if (isNaN(d.getTime())) return String(t).replace('T', ' ').slice(0, 19);
        const p = n => String(n).padStart(2, '0');
        return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
    }

    function escapeHtml(s) {
        return String(s == null ? '' : s)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }

    function roleText(role) {
        if (role === 'user') return '用户';
        if (role === 'assistant') return '助手';
        if (role === 'admin') return '管理员';
        return role || '-';
    }

    // ========== 概览指标 ==========
    function loadOverview() {
        return API._get(`${API_BASE}/stats/overview`).then(result => {
            if (result.success) {
                setText('adTotalUsers', result.data.totalUsers);
                setText('adActiveUsers', result.data.activeUsers);
                setText('adTotalCheckins', result.data.totalCheckins);
                setText('adTodayCheckins', result.data.todayCheckins);
                setText('adAssessments', result.data.totalAssessments);
                setText('adPlans', result.data.totalPlans);
            }
        });
    }

    // ========== AI 咨询记录 ==========
    function renderChats(records) {
        const body = document.getElementById('chatTableBody');
        const empty = document.getElementById('chatEmpty');
        const list = records || [];
        empty.classList.toggle('hidden', list.length > 0);
        if (list.length === 0) {
            body.innerHTML = '';
            return;
        }
        body.innerHTML = list.map((r, i) => `
            <tr class="border-b border-gray-50 hover:bg-gray-50 ${i % 2 ? 'bg-gray-50/50' : ''}">
                <td class="px-4 py-3 font-medium text-gray-800">${escapeHtml(r.username)}</td>
                <td class="px-4 py-3">
                    <span class="px-2 py-0.5 rounded-full text-xs ${r.role === 'assistant' ? 'bg-purple-100 text-purple-600' : 'bg-blue-100 text-blue-600'}">${roleText(r.role)}</span>
                </td>
                <td class="px-4 py-3 text-gray-600 chat-content" title="${escapeHtml(r.content)}">${escapeHtml(r.content)}</td>
                <td class="px-4 py-3 text-gray-400 text-xs">${fmtTime(r.created_at)}</td>
            </tr>`).join('');
    }

    function loadChats(filter) {
        const url = filter ? `${API_BASE}/admin/chat-records?user=${encodeURIComponent(filter)}` : `${API_BASE}/admin/chat-records`;
        return API._get(url).then(result => {
            if (result.success) renderChats(result.data);
        });
    }

    // ========== 用户管理 ==========
    function renderUsers(users) {
        const body = document.getElementById('userTableBody');
        const list = users || [];
        body.innerHTML = list.map((u, i) => `
            <tr class="border-b border-gray-50 hover:bg-gray-50 ${i % 2 ? 'bg-gray-50/50' : ''}">
                <td class="px-4 py-3 text-gray-400">${i + 1}</td>
                <td class="px-4 py-3 font-medium text-gray-800">${escapeHtml(u.username)}</td>
                <td class="px-4 py-3">
                    <span class="px-2 py-0.5 rounded-full text-xs ${u.role === 'admin' ? 'bg-red-100 text-red-600' : 'bg-green-100 text-green-600'}">${roleText(u.role)}</span>
                </td>
                <td class="px-4 py-3 text-gray-400 text-xs">${fmtTime(u.created_at)}</td>
            </tr>`).join('');
    }

    function loadUsers() {
        return API._get(`${API_BASE}/admin/users`).then(result => {
            if (result.success) renderUsers(result.data);
        });
    }

    // ========== 切换标签 ==========
    function switchTab(tab) {
        const isChat = tab === 'chat';
        document.getElementById('panelChat').classList.toggle('hidden', !isChat);
        document.getElementById('panelUsers').classList.toggle('hidden', isChat);
        const tabChat = document.getElementById('tabChat');
        const tabUsers = document.getElementById('tabUsers');
        if (isChat) {
            tabChat.classList.add('bg-red-100', 'text-red-600');
            tabChat.classList.remove('text-gray-500');
            tabUsers.classList.remove('bg-red-100', 'text-red-600');
            tabUsers.classList.add('text-gray-500');
        } else {
            tabUsers.classList.add('bg-red-100', 'text-red-600');
            tabUsers.classList.remove('text-gray-500');
            tabChat.classList.remove('bg-red-100', 'text-red-600');
            tabChat.classList.add('text-gray-500');
        }
    }

    function filterChats() {
        const filter = document.getElementById('chatFilter').value.trim();
        loadChats(filter);
    }

    function clearChatFilter() {
        document.getElementById('chatFilter').value = '';
        loadChats('');
    }

    // ========== 加载 ==========
    function loadAll() {
        document.getElementById('loadingBox').classList.remove('hidden');
        document.getElementById('dashboard').classList.add('hidden');
        Promise.all([
            loadOverview(),
            loadChats(''),
            loadUsers()
        ]).then(() => {
            document.getElementById('loadingBox').classList.add('hidden');
            document.getElementById('dashboard').classList.remove('hidden');
        }).catch(e => {
            console.error('管理平台加载失败:', e);
            document.getElementById('loadingBox').classList.add('hidden');
            document.getElementById('dashboard').classList.remove('hidden');
            alert('数据加载失败，请确认后端服务已启动（python app.py）');
        });
    }

    function refreshAll() {
        loadAll();
    }

    // 暴露给页面 onclick
    window.switchTab = switchTab;
    window.filterChats = filterChats;
    window.clearChatFilter = clearChatFilter;
    window.refreshAll = refreshAll;

    document.addEventListener('DOMContentLoaded', loadAll);
})();
