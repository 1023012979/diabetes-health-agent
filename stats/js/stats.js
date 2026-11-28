/**
 * 数据统计看板脚本
 * 通过 /api/stats/* 接口获取聚合数据并用 ECharts 渲染
 */
(function () {
    'use strict';

    const API_BASE = (typeof CONFIG !== 'undefined' && CONFIG.backendBase) || 'http://localhost:5000/api';

    const charts = {};
    let trendData = null;   // 近30天打卡趋势（缓存，7天视图切片使用）
    let trendDays = 7;      // 当前打卡趋势显示天数

    const PALETTE = ['#10b981', '#14b8a6', '#3b82f6', '#f59e0b', '#8b5cf6', '#ef4444'];

    // ========== 工具 ==========
    function fmtDate(d) {
        const p = String(d).split('-');
        return p.length === 3 ? `${p[1]}-${p[2]}` : String(d);
    }

    function showEmpty(id, show) {
        const el = document.getElementById(id);
        if (el) el.classList.toggle('hidden', !show);
    }

    function hasData(list) {
        return Array.isArray(list) && list.some(v => Number(v) > 0);
    }

    function initChart(id) {
        const dom = document.getElementById(id);
        if (!dom) return null;
        const chart = echarts.init(dom);
        charts[id] = chart;
        return chart;
    }

    // ========== 渲染函数 ==========
    function renderOverview(d) {
        setText('ovTotalUsers', d.totalUsers);
        setText('ovActiveUsers', d.activeUsers);
        setText('ovTotalCheckins', d.totalCheckins);
        setText('ovTodayCheckins', d.todayCheckins);
        setText('ovAssessments', d.totalAssessments);
        setText('ovPlans', d.totalPlans);
    }
    function setText(id, v) {
        const el = document.getElementById(id);
        if (el) el.textContent = v == null ? '-' : String(v);
    }

    function renderTrend(dates, counts) {
        const chart = charts.chartTrend || initChart('chartTrend');
        if (!chart) return;
        showEmpty('emptyTrend', !hasData(counts));
        chart.setOption({
            tooltip: { trigger: 'axis' },
            grid: { left: 40, right: 16, top: 20, bottom: 30 },
            xAxis: { type: 'category', data: dates.map(fmtDate), axisLine: { lineStyle: { color: '#d1d5db' } }, axisLabel: { color: '#6b7280', fontSize: 13, interval: Math.ceil(dates.length / 8) - 1 } },
            yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f3f4f6' } }, axisLabel: { color: '#9ca3af', fontSize: 13 } },
            series: [{
                type: 'line', data: counts, smooth: true, symbol: 'circle', symbolSize: 6,
                lineStyle: { width: 3, color: '#10b981' },
                itemStyle: { color: '#10b981' },
                areaStyle: {
                    color: {
                        type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
                        colorStops: [{ offset: 0, color: 'rgba(16,185,129,0.30)' }, { offset: 1, color: 'rgba(16,185,129,0.02)' }]
                    }
                }
            }]
        }, true);
    }

    function renderTypeDist(items) {
        const chart = charts.chartTypeDist || initChart('chartTypeDist');
        if (!chart) return;
        const empty = !items || items.length === 0 || items.every(i => i.count === 0);
        showEmpty('emptyTypeDist', empty);
        const data = (items || []).slice().reverse();
        chart.setOption({
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: 10, right: 30, top: 10, bottom: 10, containLabel: true },
            xAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f3f4f6' } }, axisLabel: { color: '#9ca3af', fontSize: 13 } },
            yAxis: { type: 'category', data: data.map(i => i.name), axisLine: { lineStyle: { color: '#d1d5db' } }, axisLabel: { color: '#374151', fontSize: 13 } },
            series: [{
                type: 'bar', data: data.map((i, idx) => ({
                    value: i.count,
                    itemStyle: { color: PALETTE[idx % PALETTE.length], borderRadius: [0, 6, 6, 0] }
                })), barWidth: 18, label: { show: true, position: 'right', color: '#6b7280', fontSize: 13 }
            }]
        }, true);
    }

    function renderRisk(dist) {
        const chart = charts.chartRisk || initChart('chartRisk');
        if (!chart) return;
        const items = (dist && dist.items) || [];
        const empty = items.length === 0 || items.every(i => i.count === 0);
        showEmpty('emptyRisk', empty);
        const colors = { '高风险': '#ef4444', '中风险': '#f59e0b', '低风险': '#10b981' };
        const total = (dist && dist.total) || 0;
        chart.setOption({
            tooltip: {
                trigger: 'item',
                formatter: p => `${p.name}<br/>人数：${p.value}（${p.percent}%）`
            },
            legend: { bottom: 0, textStyle: { color: '#6b7280' } },
            series: [{
                type: 'pie', radius: ['45%', '70%'], center: ['50%', '45%'],
                itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
                label: { formatter: '{b}\n{d}%', color: '#374151', fontSize: 14 },
                data: items.map(i => ({ name: i.level, value: i.count, itemStyle: { color: colors[i.level] || '#9ca3af' } }))
            }],
            graphic: total > 0 ? [{
                type: 'text', left: 'center', top: '40%', style: { text: `${total}人`, fontSize: 24, fontWeight: 'bold', fill: '#374151' }
            }] : []
        }, true);
    }

    function renderScoreDist(items) {
        const chart = charts.chartScoreDist || initChart('chartScoreDist');
        if (!chart) return;
        showEmpty('emptyScoreDist', !items || items.every(i => i.count === 0));
        chart.setOption({
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: 10, right: 16, top: 20, bottom: 30, containLabel: true },
            xAxis: { type: 'category', data: (items || []).map(i => `${i.bucket}分`), axisLine: { lineStyle: { color: '#d1d5db' } }, axisLabel: { color: '#374151', fontSize: 13 } },
            yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f3f4f6' } }, axisLabel: { color: '#9ca3af', fontSize: 13 } },
            series: [{
                type: 'bar', data: (items || []).map(i => ({
                    value: i.count,
                    itemStyle: { color: '#3b82f6', borderRadius: [6, 6, 0, 0] }
                })), barWidth: 36, label: { show: true, position: 'top', color: '#6b7280', fontSize: 13 }
            }]
        }, true);
    }

    function renderUsers(dates, counts) {
        const chart = charts.chartUsers || initChart('chartUsers');
        if (!chart) return;
        showEmpty('emptyUsers', !hasData(counts));
        chart.setOption({
            tooltip: { trigger: 'axis' },
            grid: { left: 40, right: 16, top: 20, bottom: 30 },
            xAxis: { type: 'category', data: dates.map(fmtDate), axisLine: { lineStyle: { color: '#d1d5db' } }, axisLabel: { color: '#6b7280', fontSize: 13, interval: 4 } },
            yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f3f4f6' } }, axisLabel: { color: '#9ca3af', fontSize: 13 } },
            series: [{
                type: 'line', data: counts, smooth: true, symbol: 'none',
                lineStyle: { width: 2.5, color: '#14b8a6' },
                itemStyle: { color: '#14b8a6' },
                areaStyle: {
                    color: {
                        type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
                        colorStops: [{ offset: 0, color: 'rgba(20,184,166,0.28)' }, { offset: 1, color: 'rgba(20,184,166,0.02)' }]
                    }
                }
            }]
        }, true);
    }

    function renderBmi(items) {
        const chart = charts.chartBmi || initChart('chartBmi');
        if (!chart) return;
        showEmpty('emptyBmi', !items || items.every(i => i.count === 0));
        chart.setOption({
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: 10, right: 16, top: 20, bottom: 30, containLabel: true },
            xAxis: { type: 'category', data: (items || []).map(i => i.bucket), axisLine: { lineStyle: { color: '#d1d5db' } }, axisLabel: { color: '#374151', fontSize: 13 } },
            yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f3f4f6' } }, axisLabel: { color: '#9ca3af', fontSize: 13 } },
            series: [{
                type: 'bar', data: (items || []).map(i => ({
                    value: i.count,
                    itemStyle: { color: '#f97316', borderRadius: [6, 6, 0, 0] }
                })), barWidth: 26, label: { show: true, position: 'top', color: '#6b7280', fontSize: 13 }
            }]
        }, true);
    }

    function renderAge(items) {
        const chart = charts.chartAge || initChart('chartAge');
        if (!chart) return;
        showEmpty('emptyAge', !items || items.every(i => i.count === 0));
        chart.setOption({
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: 10, right: 16, top: 20, bottom: 30, containLabel: true },
            xAxis: { type: 'category', data: (items || []).map(i => i.bucket), axisLine: { lineStyle: { color: '#d1d5db' } }, axisLabel: { color: '#374151', fontSize: 13 } },
            yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f3f4f6' } }, axisLabel: { color: '#9ca3af', fontSize: 13 } },
            series: [{
                type: 'bar', data: (items || []).map(i => ({
                    value: i.count,
                    itemStyle: { color: '#8b5cf6', borderRadius: [6, 6, 0, 0] }
                })), barWidth: 22, label: { show: true, position: 'top', color: '#6b7280', fontSize: 13 }
            }]
        }, true);
    }

    function renderGender(items) {
        const chart = charts.chartGender || initChart('chartGender');
        if (!chart) return;
        const list = items || [];
        showEmpty('emptyGender', list.length === 0 || list.every(i => i.count === 0));
        const colors = { '男': '#10b981', '女': '#f43f5e', '未知': '#9ca3af' };
        chart.setOption({
            tooltip: { trigger: 'item', formatter: p => `${p.name}<br/>人数：${p.value}` },
            legend: { bottom: 0, textStyle: { color: '#6b7280' } },
            series: [{
                type: 'pie', radius: ['40%', '68%'], center: ['50%', '45%'],
                itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
                label: { formatter: '{b}\n{d}%', color: '#374151', fontSize: 14 },
                data: list.map(i => ({ name: i.gender, value: i.count, itemStyle: { color: colors[i.gender] || '#9ca3af' } }))
            }]
        }, true);
    }

    // ========== 数据加载 ==========
    function loadAll() {
        document.getElementById('loadingBox').classList.remove('hidden');
        document.getElementById('dashboard').classList.add('hidden');

        Promise.all([
            API._get(`${API_BASE}/stats/overview`),
            API._get(`${API_BASE}/stats/checkins?days=30`),
            API._get(`${API_BASE}/stats/risk`),
            API._get(`${API_BASE}/stats/users?days=30`),
            API._get(`${API_BASE}/stats/profiles`)
        ]).then(results => {
            const [ov, ck, rk, us, pf] = results;
            if (ov.success) renderOverview(ov.data);
            if (ck.success) {
                trendData = ck.data.trend;
                renderTrend(trendData.dates, trendData.counts);
                renderTypeDist(ck.data.typeDist);
            }
            if (rk.success) {
                renderRisk(rk.data.levelDist);
                renderScoreDist(rk.data.scoreDist);
            }
            if (us.success) renderUsers(us.data.dates, us.data.counts);
            if (pf.success) {
                renderBmi(pf.data.bmi);
                renderAge(pf.data.age);
                renderGender(pf.data.gender);
            }

            document.getElementById('loadingBox').classList.add('hidden');
            document.getElementById('dashboard').classList.remove('hidden');
            initTrendTabs();
            // 修复：图表在隐藏容器中初始化会导致画布尺寸为 0（首次进入偏小）。
            // 容器可见后主动重算一次尺寸，双 rAF 确保布局已稳定
            requestAnimationFrame(() => {
                requestAnimationFrame(() => {
                    Object.values(charts).forEach(c => c && c.resize());
                });
            });
        }).catch(e => {
            console.error('统计接口加载失败:', e);
            document.getElementById('loadingBox').classList.add('hidden');
            document.getElementById('dashboard').classList.remove('hidden');
            alert('统计数据加载失败，请确认后端服务已启动（python app.py）');
        });
    }

    // ========== 打卡趋势 7/30 天切换 ==========
    function initTrendTabs() {
        const tab = document.getElementById(trendDays === 7 ? 'tab7' : 'tab30');
        if (tab) tab.classList.add('bg-white', 'shadow-sm', 'text-green-600');
    }

    function setTrendDays(days) {
        trendDays = days;
        ['tab7', 'tab30'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.classList.remove('bg-white', 'shadow-sm', 'text-green-600');
        });
        initTrendTabs();
        if (!trendData) return;
        if (days === 7) {
            renderTrend(trendData.dates.slice(-7), trendData.counts.slice(-7));
        } else {
            renderTrend(trendData.dates, trendData.counts);
        }
    }

    function refreshAll() {
        loadAll();
    }

    window.addEventListener('resize', () => {
        Object.values(charts).forEach(c => c && c.resize());
    });

    // 兜底：页面完全加载后再次校正图表尺寸
    window.addEventListener('load', () => {
        Object.values(charts).forEach(c => c && c.resize());
    });

    // 暴露给页面 onclick
    window.setTrendDays = setTrendDays;
    window.refreshAll = refreshAll;

    document.addEventListener('DOMContentLoaded', loadAll);
})();
