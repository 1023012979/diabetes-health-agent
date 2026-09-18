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

    if (CONFIG.mode === 'backend') {
        const result = await API.getPlan ? await API.getPlan(currentUser) : null;
        if (result && result.success && result.data) {
            renderPlan(result.data);
            return;
        }
    }
    // mock模式或后端无数据时，读localStorage
    const savedPlan = localStorage.getItem('da_life_plan');
    if (savedPlan) {
        renderPlan(JSON.parse(savedPlan));
    }
}

// 生成方案
async function generatePlan() {
    document.getElementById('loadingOverlay').classList.remove('hidden');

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

    const res = await API.getLifePlan(userInfo);
    document.getElementById('loadingOverlay').classList.add('hidden');
    if (res.success) {
        localStorage.setItem('da_life_plan', JSON.stringify(res.data));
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

// 渲染方案
function renderPlan(plan) {
    document.getElementById('emptyState').classList.add('hidden');
    document.getElementById('planContent').classList.remove('hidden');

    // 饮食方案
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

    // 运动方案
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

    // 健康小贴士
    const tips = plan.tips || [];
    document.getElementById('healthTips').innerHTML = tips.map((tip, i) => `
        <div class="flex items-start">
            <span class="w-5 h-5 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-xs font-bold mr-2 flex-shrink-0">${i + 1}</span>
            <p class="text-sm text-gray-600">${tip}</p>
        </div>
    `).join('');
}
