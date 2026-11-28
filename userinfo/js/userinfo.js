/**
 * 个人信息页脚本
 * 支持 mock / backend 两种模式
 */
window.onload = function () {
    if (!Utils.checkLogin()) return;
    loadUserInfo();
};

// 加载用户信息
async function loadUserInfo() {
    const currentUser = DataStore.getCurrentUser();
    const result = await API.getProfile(currentUser);
    const profile = result.success ? result.data : null;

    if (!profile) {
        document.getElementById('emptyState').classList.remove('hidden');
        document.getElementById('filledState').classList.add('hidden');
        return;
    }

    document.getElementById('emptyState').classList.add('hidden');
    document.getElementById('filledState').classList.remove('hidden');

    document.getElementById('infoAge').textContent = profile.age + ' 岁';
    document.getElementById('infoGender').textContent = profile.gender === 'male' ? '男' : '女';
    document.getElementById('infoFamily').textContent = profile.familyHistory === 'yes' ? '有' : '无';
    document.getElementById('infoHeight').textContent = profile.height + ' cm';
    document.getElementById('infoWeight').textContent = profile.weight + ' kg';

    const bmi = profile.bmi || (profile.weight / ((profile.height / 100) ** 2)).toFixed(1);
    const bmiElement = document.getElementById('infoBmi');
    bmiElement.textContent = bmi;
    if (bmi < 18.5) bmiElement.className = 'text-sm font-medium text-blue-600';
    else if (bmi < 24) bmiElement.className = 'text-sm font-medium text-green-600';
    else if (bmi < 28) bmiElement.className = 'text-sm font-medium text-orange-600';
    else bmiElement.className = 'text-sm font-medium text-red-600';

    document.getElementById('infoWaist').textContent = profile.waistline ? profile.waistline + ' cm' : '未填写';
    document.getElementById('infoPressure').textContent = profile.systolicPressure ? profile.systolicPressure + ' mmHg' : '未填写';

    const diseaseElement = document.getElementById('infoDisease');
    if (profile.hasDiabetes === 'yes') {
        diseaseElement.textContent = '已确诊：' + (profile.diabetesType || '糖尿病');
        diseaseElement.className = 'text-sm font-medium text-red-600';
    } else {
        diseaseElement.textContent = '未患病';
        diseaseElement.className = 'text-sm font-medium text-green-600';
        if (profile.assessment) {
            document.getElementById('riskSection').classList.remove('hidden');
            const assessment = profile.assessment;
            document.getElementById('infoScore').textContent = assessment.score + ' 分';
            const riskLevelElement = document.getElementById('infoRiskLevel');
            riskLevelElement.textContent = assessment.riskLevel;
            if (assessment.riskLevel === '高风险') riskLevelElement.className = 'text-sm font-bold text-red-600';
            else if (assessment.riskLevel === '中风险') riskLevelElement.className = 'text-sm font-bold text-orange-600';
            else riskLevelElement.className = 'text-sm font-bold text-green-600';
            document.getElementById('infoRiskDesc').textContent = assessment.riskDesc;
            document.getElementById('infoAdvice').textContent = assessment.advice;
        }
    }
}

// 跳转到编辑页面
function goToEdit() {
    window.location.href = 'diabetesinfo.html';
}
