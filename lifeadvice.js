/**
 * 生活打卡页脚本
 * 支持 mock / backend 两种模式
 */
let currentUser = '';
let checkedItems = [];

window.onload = function () {
    currentUser = DataStore.getCurrentUser();
    if (!currentUser) {
        Utils.showToast('请先登录');
        setTimeout(() => { Utils.goToLogin(); }, 1000);
        return;
    }
    document.getElementById('todayDate').textContent = Utils.getToday();
    loadCheckins();
};

// 加载今日打卡数据
async function loadCheckins() {
    const today = Utils.getToday();
    const result = await API.getCheckins(currentUser, today);
    checkedItems = result.success ? result.data : [];
    renderCheckinList();
    updateProgress();
    updateStats();
}

// 渲染打卡列表
function renderCheckinList() {
    document.getElementById('checkinList').innerHTML = MockData.checkinItems.map(item => {
        const isChecked = checkedItems.includes(item.id);
        return `
            <div class="flex items-center p-3 rounded-lg ${isChecked ? 'bg-green-50 border border-green-200' : 'bg-gray-50'}" onclick="toggleCheckin('${item.id}')">
                <div class="w-12 h-12 rounded-full flex items-center justify-center mr-3 ${isChecked ? 'bg-green-500' : 'bg-gray-200'}">
                    <i class="fas fa-${item.icon} ${isChecked ? 'text-white' : 'text-gray-500'} text-lg"></i>
                </div>
                <div class="flex-1">
                    <h4 class="text-sm font-semibold ${isChecked ? 'text-green-700' : 'text-gray-800'}">${item.name}</h4>
                    <p class="text-xs text-gray-500">${item.desc}</p>
                </div>
                <div class="w-8 h-8 rounded-full flex items-center justify-center ${isChecked ? 'bg-green-500' : 'bg-gray-200 border-2 border-gray-300'}">
                    ${isChecked ? '<i class="fas fa-check text-white text-sm"></i>' : ''}
                </div>
            </div>
        `;
    }).join('');
}

// 切换打卡状态
async function toggleCheckin(itemId) {
    const today = Utils.getToday();
    if (checkedItems.includes(itemId)) {
        await API.cancelCheckin(currentUser, today, itemId);
        checkedItems = checkedItems.filter(i => i !== itemId);
        Utils.showToast('已取消打卡');
    } else {
        await API.doCheckin(currentUser, today, itemId);
        checkedItems.push(itemId);
        Utils.showToast('打卡成功，继续加油！');
    }
    renderCheckinList();
    updateProgress();
    updateStats();
}

// 更新进度
function updateProgress() {
    const total = MockData.checkinItems.length;
    const count = checkedItems.length;
    const percent = Math.round((count / total) * 100);
    document.getElementById('progressBar').style.width = percent + '%';
    document.getElementById('progressText').textContent = `${count}/${total}`;
    const encourageText = document.getElementById('encourageText');
    if (count === 0) encourageText.textContent = '开始今天的健康打卡吧！';
    else if (count < total / 2) encourageText.textContent = '不错的开始，继续保持！';
    else if (count < total) encourageText.textContent = '太棒了，马上就完成全部打卡了！';
    else encourageText.textContent = '今日全部打卡完成，太棒了！';
}

// 更新统计
async function updateStats() {
    const result = await API.getCheckinStats(currentUser);
    if (result.success) {
        document.getElementById('totalDays').textContent = result.data.totalDays;
        document.getElementById('totalCheckins').textContent = result.data.totalCheckins;
        // 连续天数（简化计算：有打卡的天数中连续的天数）
        document.getElementById('streakDays').textContent = result.data.totalDays;
    }
}

// 显示打卡记录
async function showRecords() {
    const result = await API.getCheckinHistory(currentUser, 7);
    const history = result.success ? result.data : {};
    const dates = Object.keys(history).sort().reverse();
    let html = '';
    if (dates.length === 0) {
        html = '<p class="text-center text-gray-400 py-8">暂无打卡记录</p>';
    } else {
        dates.forEach(date => {
            const items = history[date];
            const itemNames = items.map(id => {
                const item = MockData.checkinItems.find(i => i.id === id);
                return item ? item.name : id;
            }).join('、');
            html += `
                <div class="py-3 border-b border-gray-100">
                    <p class="text-sm font-medium text-gray-800">${date}</p>
                    <p class="text-xs text-gray-500 mt-1">已打卡：${itemNames}</p>
                </div>
            `;
        });
    }
    document.getElementById('recordsContent').innerHTML = html;
    document.getElementById('recordsModal').classList.remove('hidden');
}

function closeRecords() {
    document.getElementById('recordsModal').classList.add('hidden');
}

// 显示打卡分析
async function showAnalysis() {
    const result = await API.getCheckinHistory(currentUser, 7);
    const history = result.success ? result.data : {};
    const typeCount = {};
    MockData.checkinItems.forEach(item => { typeCount[item.id] = 0; });
    Object.values(history).forEach(items => {
        items.forEach(type => { if (typeCount[type] !== undefined) typeCount[type]++; });
    });
    const maxCount = Math.max(...Object.values(typeCount), 1);
    let html = '<div class="space-y-3">';
    MockData.checkinItems.forEach(item => {
        const count = typeCount[item.id];
        const percent = (count / maxCount) * 100;
        html += `
            <div>
                <div class="flex justify-between text-sm mb-1">
                    <span class="text-gray-700">${item.name}</span>
                    <span class="text-gray-500">${count}次</span>
                </div>
                <div class="h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div class="h-full bg-blue-500 rounded-full" style="width: ${percent}%"></div>
                </div>
            </div>
        `;
    });
    html += '</div>';
    document.getElementById('analysisContent').innerHTML = html;
    document.getElementById('analysisModal').classList.remove('hidden');
}

function closeAnalysis() {
    document.getElementById('analysisModal').classList.add('hidden');
}
