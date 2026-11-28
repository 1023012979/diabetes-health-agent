/**
 * 方案定制页脚本
 * 支持 mock / backend 两种模式
 */
window.onload = function () {
    loadSavedPlan();
};

// 加载已保存的方案
async function loadSavedPlan() {
    const currentUser = DataStore.getCurrentUser();
    if (!currentUser) return;

    if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
        const result = await API.getPlan ? await API.getPlan(currentUser) : null;
        if (result && result.success && result.data) {
            renderPlan(result.data);
            return;
        }
    }
    // 按用户名读localStorage
    const savedPlan = localStorage.getItem('da_life_plan_' + currentUser);
    if (savedPlan) {
        renderPlan(JSON.parse(savedPlan));
    }
}

// 生成方案
async function generatePlan() {
    document.getElementById('loadingOverlay').classList.remove('hidden'); document.getElementById('loadingOverlay').classList.add('flex');

    const currentUser = DataStore.getCurrentUser();
    let userProfile = null;
    if (currentUser) {
        const result = await API.getProfile(currentUser);
        userProfile = result.success ? result.data : null;
    }

    const userInfo = userProfile || {
        age: 40, gender: 'male', height: 170, weight: 70,
        hasDiabetes: 'no', diabetesType: ''
    };
    userInfo.username = currentUser || '';
    // 风险等级存在 assessment 里
    if (userProfile && userProfile.assessment) {
        userInfo.riskLevel = userProfile.assessment.riskLevel;
    }

    const res = await API.getLifePlan(userInfo);
    document.getElementById('loadingOverlay').classList.add('hidden'); document.getElementById('loadingOverlay').classList.remove('flex');
    if (res.success) {
        localStorage.setItem('da_life_plan_' + currentUser, JSON.stringify(res.data));
        renderPlan(res.data);
        Utils.showToast('方案生成成功');
    }
}

// 统一格式转换
function normalizeDietItem(item) {
    return {
        time: item.time || item.meal || '加餐',
        content: item.content || item.food || '',
        calories: item.calories ? (typeof item.calories === 'number' ? `约${item.calories}千卡` : item.calories) : ''
    };
}

function normalizeExerciseItem(item) {
    return {
        day: item.day || '周一',
        content: item.content || `${item.type || '运动'} ${item.duration || ''}`.trim(),
        intensity: item.intensity || '中等强度'
    };
}

// 轻量 Markdown 渲染（只覆盖本项目用到的语法：标题/加粗/列表/段落）
function renderMarkdown(md) {
    if (!md) return '';
    let html = String(md)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

    // 代码块 / 表格先保留（不做复杂处理）
    // 标题 ## / ###
    html = html.replace(/^####\s+(.*)$/gm, '<h5 class="font-bold text-gray-800 mt-3 mb-1">$1</h5>');
    html = html.replace(/^###\s+(.*)$/gm, '<h4 class="font-bold text-gray-800 mt-3 mb-1">$1</h4>');
    html = html.replace(/^##\s+(.*)$/gm, '<h3 class="font-bold text-base text-gray-800 mt-4 mb-2 pb-1 border-b border-orange-200">$1</h3>');
    html = html.replace(/^#\s+(.*)$/gm, '<h3 class="font-bold text-base text-gray-800 mt-4 mb-2">$1</h3>');

    // 加粗 **text**
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-semibold text-gray-900">$1</strong>');

    // 无序列表 - item（连续行包成 <ul>）
    const lines = html.split('\n');
    let out = [], inList = false;
    for (let line of lines) {
        const t = line.trim();
        if (/^[-*]\s+/.test(t)) {
            if (!inList) { out.push('<ul class="list-disc pl-5 space-y-1 my-1">'); inList = true; }
            out.push('<li class="text-sm text-gray-700">' + t.replace(/^[-*]\s+/, '') + '</li>');
        } else {
            if (inList) { out.push('</ul>'); inList = false; }
            out.push(line);
        }
    }
    if (inList) out.push('</ul>');
    html = out.join('\n');

    // 有序列表 1. item
    html = html.replace(/^(\d+)\.\s+(.*)$/gm, '<div class="flex"><span class="text-orange-500 font-bold mr-2">$1.</span><span class="text-gray-700">$2</span></div>');

    // 段落：连续非标签行包成 <p>
    html = html
        .split(/\n{2,}/)
        .map(block => {
            const b = block.trim();
            if (!b) return '';
            if (/^<(h\d|ul|li|div|p)/.test(b)) return b;
            return '<p class="text-sm text-gray-700 leading-relaxed my-1">' + b.replace(/\n/g, '<br>') + '</p>';
        })
        .join('\n');

    return html;
}

// 渲染方案
function renderPlan(plan) {
    document.getElementById('emptyState').classList.add('hidden');
    document.getElementById('planContent').classList.remove('hidden');

    // 饮食方案
    if (typeof plan.diet === 'string') {
        document.getElementById('dietPlan').innerHTML =
            '<div class="p-4 bg-orange-50 rounded-lg markdown-body">' + renderMarkdown(plan.diet) + '</div>';
    } else {
        const dietItems = (plan.diet || []).map(normalizeDietItem);
        document.getElementById('dietPlan').innerHTML = dietItems.map(item => `
            <div class="flex items-start p-3 bg-orange-50 rounded-lg">
                <div class="w-16 flex-shrink-0">
                    <span class="text-xs font-bold text-orange-700 bg-orange-200 px-2 py-1 rounded">${item.time}</span>
                </div>
                <div class="flex-1 ml-3">
                    <p class="text-sm text-gray-700 mb-1">${item.content}</p>
                    ${item.calories ? `<span class="text-xs text-gray-400">${item.calories}</span>` : ''}
                </div>
            </div>
        `).join('');
    }

    // 运动方案
    if (typeof plan.exercise === 'string' && plan.exercise) {
        document.getElementById('exercisePlan').innerHTML =
            '<div class="p-4 bg-green-50 rounded-lg markdown-body">' + renderMarkdown(plan.exercise) + '</div>';
    } else {
        const exerciseItems = (plan.exercise || []).map(normalizeExerciseItem);
        document.getElementById('exercisePlan').innerHTML = exerciseItems.map(item => `
            <div class="flex items-center p-3 bg-green-50 rounded-lg">
                <div class="w-12 flex-shrink-0 text-center">
                    <span class="text-xs font-bold text-green-700">${item.day}</span>
                </div>
                <div class="flex-1 ml-2">
                    <p class="text-sm text-gray-700">${item.content}</p>
                </div>
                <span class="text-xs text-green-600 bg-green-100 px-2 py-0.5 rounded">${item.intensity}</span>
            </div>
        `).join('');
    }

    // 健康小贴士
    const tips = plan.tips || [];
    if (typeof tips === 'string' && tips) {
        document.getElementById('healthTips').innerHTML =
            '<div class="p-3 bg-blue-50 rounded-lg markdown-body">' + renderMarkdown(tips) + '</div>';
    } else if (tips.length > 0) {
        document.getElementById('healthTips').innerHTML = tips.map((tip, i) => `
            <div class="flex items-start">
                <span class="w-5 h-5 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-xs font-bold mr-2 flex-shrink-0">${i + 1}</span>
                <p class="text-sm text-gray-600">${tip}</p>
            </div>
        `).join('');
    } else {
        document.getElementById('healthTips').innerHTML = '';
    }
}

function goHome() {
    Utils.navigateTo('main/main.html');
}
