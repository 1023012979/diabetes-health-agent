/**
 * 风险评估结果页脚本
 */
window.onload = function () {
    if (!Utils.checkLogin()) return;
    renderAssessment();
};

async function renderAssessment() {
    const result = JSON.parse(localStorage.getItem('da_assessment_result') || 'null');
    if (!result) {
        // 如果没有评估结果，返回信息填写页
        window.location.href = 'healthinfo.html';
        return;
    }

    const currentUser = DataStore.getCurrentUser();
    // 从后端API获取健康档案（兼容backend模式）
    let profile = null;
    if (currentUser) {
        const profileResult = await API.getProfile(currentUser);
        if (profileResult.success && profileResult.data) {
            profile = profileResult.data;
        }
    }

    // 空值保护
    result.riskLevel = result.riskLevel || '未知';
    result.totalScore = result.totalScore ?? result.score ?? 0;
    result.riskDesc = result.riskDesc || '暂无评估描述';
    result.advice = result.advice || '暂无健康建议';
    result.bmi = result.bmi || '-';
    result.needDoctor = result.needDoctor || 'no';
    result.doctorTip = result.doctorTip || '';

    let riskColor, riskBgColor, riskIcon, riskGradient;

    if (result.riskLevel === '高风险') {
        riskColor = 'text-red-600';
        riskBgColor = 'bg-red-50 border-red-200';
        riskIcon = 'fa-exclamation-triangle';
        riskGradient = 'from-red-500 to-orange-500';
    } else if (result.riskLevel === '中风险') {
        riskColor = 'text-orange-600';
        riskBgColor = 'bg-orange-50 border-orange-200';
        riskIcon = 'fa-exclamation-circle';
        riskGradient = 'from-orange-500 to-yellow-500';
    } else {
        riskColor = 'text-green-600';
        riskBgColor = 'bg-green-50 border-green-200';
        riskIcon = 'fa-check-circle';
        riskGradient = 'from-green-500 to-teal-500';
    }

    document.getElementById('assessmentContent').innerHTML = `
        <!-- 风险等级卡片 -->
        <div class="bg-gradient-to-br ${riskGradient} rounded-2xl p-6 text-white shadow-lg mb-4">
            <div class="text-center">
                <i class="fas ${riskIcon} text-5xl mb-3 opacity-90"></i>
                <h2 class="text-2xl font-bold mb-1">${result.riskLevel}</h2>
                <p class="text-sm opacity-90 mb-4">糖尿病风险评估结果</p>
                <div class="inline-block bg-white bg-opacity-20 rounded-full px-6 py-2">
                    <span class="text-sm">综合评分：</span>
                    <span class="text-3xl font-bold">${result.totalScore ?? result.score}</span>
                </div>
            </div>
        </div>

        <!-- 评分说明 -->
        <div class="bg-white rounded-xl p-4 shadow-sm mb-4">
            <h3 class="text-base font-bold text-gray-800 mb-3">评分标准说明</h3>
            <div class="space-y-2 text-sm">
                <div class="flex items-center">
                    <div class="w-3 h-3 bg-green-500 rounded-full mr-2"></div>
                    <span class="text-gray-600">0-14分：低风险</span>
                </div>
                <div class="flex items-center">
                    <div class="w-3 h-3 bg-orange-500 rounded-full mr-2"></div>
                    <span class="text-gray-600">15-24分：中风险</span>
                </div>
                <div class="flex items-center">
                    <div class="w-3 h-3 bg-red-500 rounded-full mr-2"></div>
                    <span class="text-gray-600">≥25分：高风险</span>
                </div>
            </div>
        </div>

        <!-- 评分构成 -->
        ${result.cdsrScore !== null && result.cdsrScore !== undefined ? `
        <div class="bg-white rounded-xl p-4 shadow-sm mb-4">
            <h3 class="text-base font-bold text-gray-800 mb-3">评分构成</h3>
            <div class="space-y-2 text-sm text-gray-600">
                <div class="flex justify-between"><span>CDRS 核心评分</span><span class="font-semibold">${result.cdsrScore} / 51</span></div>
                <div class="flex justify-between"><span>生活方式修正</span><span class="font-semibold">+${result.lifestyleAdj}</span></div>
                <div class="flex justify-between"><span>综合评分</span><span class="font-semibold text-gray-800">${result.totalScore}</span></div>
                ${result.glucoseLevel ? `<div class="flex justify-between"><span>血糖状态</span><span class="font-semibold">${result.glucoseLevel}</span></div>` : ''}
            </div>
        </div>` : ''}

        <!-- 就医提示 -->
        ${result.needDoctor === 'yes' ? `
        <div class="bg-red-50 rounded-xl p-4 border border-red-200 mb-4">
            <h3 class="text-base font-bold text-red-700 mb-2 flex items-center"><i class="fas fa-stethoscope mr-2"></i>就医提示</h3>
            <p class="text-sm text-red-600 leading-relaxed whitespace-pre-line">${result.doctorTip || '建议尽快到内分泌科就诊，做进一步检查。'}</p>
        </div>` : ''}

        <!-- 个人信息摘要 -->
        ${profile ? `
        <div class="bg-white rounded-xl p-4 shadow-sm mb-4">
            <h3 class="text-base font-bold text-gray-800 mb-3">您的健康数据</h3>
            <div class="grid grid-cols-2 gap-3 text-sm">
                <div class="bg-gray-50 rounded-lg p-3">
                    <p class="text-gray-500 text-xs mb-1">年龄</p>
                    <p class="font-semibold text-gray-800">${profile.age} 岁</p>
                </div>
                <div class="bg-gray-50 rounded-lg p-3">
                    <p class="text-gray-500 text-xs mb-1">性别</p>
                    <p class="font-semibold text-gray-800">${profile.gender === 'male' ? '男' : '女'}</p>
                </div>
                <div class="bg-gray-50 rounded-lg p-3">
                    <p class="text-gray-500 text-xs mb-1">BMI</p>
                    <p class="font-semibold text-gray-800">${result.bmi}</p>
                </div>
                <div class="bg-gray-50 rounded-lg p-3">
                    <p class="text-gray-500 text-xs mb-1">家族史</p>
                    <p class="font-semibold text-gray-800">${profile.familyHistory === 'yes' ? '有' : '无'}</p>
                </div>
                <div class="bg-gray-50 rounded-lg p-3">
                    <p class="text-gray-500 text-xs mb-1">腰围${result.waistlineFinal ? '（计算值）' : ''}</p>
                    <p class="font-semibold text-gray-800">${result.waistlineFinal || profile.waistline || '-'} cm</p>
                </div>
                <div class="bg-gray-50 rounded-lg p-3">
                    <p class="text-gray-500 text-xs mb-1">收缩压${result.pressureFinal ? '（计算值）' : ''}</p>
                    <p class="font-semibold text-gray-800">${result.pressureFinal || profile.systolicPressure || '-'} mmHg</p>
                </div>
            </div>
        </div>
        ` : ''}

        <!-- 风险评估说明 -->
        <div class="bg-white rounded-xl p-4 shadow-sm mb-4">
            <h3 class="text-base font-bold text-gray-800 mb-3">评估说明</h3>
            <p class="text-sm text-gray-600 leading-relaxed">${result.riskDesc}</p>
        </div>

        <!-- 健康建议 -->
        <div class="bg-blue-50 rounded-xl p-4 border border-blue-100 mb-4">
            <h3 class="text-base font-bold text-blue-800 mb-3 flex items-center">
                <i class="fas fa-lightbulb mr-2"></i>健康建议
            </h3>
            <div class="text-sm text-blue-700 leading-relaxed whitespace-pre-line">${result.advice}</div>
        </div>

        <!-- 温馨提示 -->
        <div class="bg-yellow-50 rounded-xl p-4 border border-yellow-100">
            <div class="flex items-start">
                <i class="fas fa-info-circle text-yellow-600 mt-0.5 mr-2"></i>
                <p class="text-xs text-yellow-700 leading-relaxed">
                    本评估结果基于《中国2型糖尿病防治指南（2020年版）》中的中国糖尿病风险评分表，仅供健康参考，不能替代专业医生的诊断。如有疑虑或身体不适，请及时就医。
                </p>
            </div>
        </div>
    `;
}

// 跳转到方案定制
function goToScheme() {
    Utils.navigateTo('scheme/scheme.html');
}

// 返回首页
function goToHome() {
    Utils.navigateTo('main/main.html');
}
