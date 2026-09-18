/**
 * 健康信息填写页脚本
 */
let gender = '';
let familyHistory = 'no';

window.onload = function () {
    if (!Utils.checkLogin()) return;

    // 加载临时数据
    const tempData = JSON.parse(localStorage.getItem('da_temp_profile') || '{}');
    if (tempData.hasDiabetes !== 'no') {
        // 如果不是未患病，返回上一步
        window.location.href = 'diabetesinfo.html';
        return;
    }

    // 加载已有信息
    const currentUser = DataStore.getCurrentUser();
    const profile = DataStore.getUserProfile(currentUser);
    if (profile) {
        if (profile.age) document.getElementById('age').value = profile.age;
        if (profile.gender) selectGender(profile.gender);
        if (profile.familyHistory) selectFamily(profile.familyHistory);
        if (profile.height) document.getElementById('height').value = profile.height;
        if (profile.weight) document.getElementById('weight').value = profile.weight;
        if (profile.waistline) document.getElementById('waistline').value = profile.waistline;
        if (profile.systolicPressure) document.getElementById('systolicPressure').value = profile.systolicPressure;
    }
};

// 选择性别
function selectGender(value) {
    gender = value;
    const maleBtn = document.getElementById('genderMale');
    const femaleBtn = document.getElementById('genderFemale');

    if (value === 'male') {
        maleBtn.className = 'p-3 border-2 border-blue-500 bg-blue-50 rounded-lg flex items-center justify-center transition';
        femaleBtn.className = 'p-3 border border-gray-300 rounded-lg flex items-center justify-center hover:border-pink-500 transition';
    } else {
        femaleBtn.className = 'p-3 border-2 border-pink-500 bg-pink-50 rounded-lg flex items-center justify-center transition';
        maleBtn.className = 'p-3 border border-gray-300 rounded-lg flex items-center justify-center hover:border-blue-500 transition';
    }
}

// 选择家族史
function selectFamily(value) {
    familyHistory = value;
    const noBtn = document.getElementById('familyNo');
    const yesBtn = document.getElementById('familyYes');

    if (value === 'no') {
        noBtn.className = 'p-3 border-2 border-blue-500 bg-blue-50 rounded-lg text-sm transition';
        yesBtn.className = 'p-3 border border-gray-300 rounded-lg text-sm hover:border-blue-500 transition';
    } else {
        yesBtn.className = 'p-3 border-2 border-blue-500 bg-blue-50 rounded-lg text-sm transition';
        noBtn.className = 'p-3 border border-gray-300 rounded-lg text-sm hover:border-blue-500 transition';
    }
}

// 提交信息
async function submitInfo() {
    const age = document.getElementById('age').value;
    const height = document.getElementById('height').value;
    const weight = document.getElementById('weight').value;
    const waistline = document.getElementById('waistline').value;
    const systolicPressure = document.getElementById('systolicPressure').value;

    // 验证
    if (!age) {
        alert('请输入年龄');
        return;
    }
    if (age < 20 || age > 74) {
        alert('本评估适用于20-74岁人群');
        return;
    }
    if (!gender) {
        alert('请选择性别');
        return;
    }
    if (!height) {
        alert('请输入身高');
        return;
    }
    if (!weight) {
        alert('请输入体重');
        return;
    }

    // 显示加载
    document.getElementById('loadingOverlay').classList.remove('hidden');

    const userInfo = {
        age: parseInt(age),
        gender: gender,
        familyHistory: familyHistory,
        height: parseFloat(height),
        weight: parseFloat(weight),
        waistline: waistline ? parseFloat(waistline) : null,
        systolicPressure: systolicPressure ? parseFloat(systolicPressure) : null
    };

    // 调用风险评估
    const res = await API.assessDiabetesRisk(userInfo);
    document.getElementById('loadingOverlay').classList.add('hidden');
    if (res.success) {
        // 保存用户信息到后端
        const currentUser = DataStore.getCurrentUser();
        const profile = { ...userInfo, hasDiabetes: 'no', ...res.data };
        await API.saveProfile(currentUser, profile);
        localStorage.removeItem('da_temp_profile');

        // 保存评估结果到临时存储，用于结果页展示
        localStorage.setItem('da_assessment_result', JSON.stringify(res.data));

        Utils.showToast('评估完成');
        setTimeout(() => {
            window.location.href = 'assessment.html';
        }, 500);
    }
}
