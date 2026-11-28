/**
 * 糖尿病情况选择页脚本
 */
let hasDiabetes = 'no';
let diabetesType = '';

window.onload = function () {
    if (!Utils.checkLogin()) return;
    // 加载已有信息
    const currentUser = DataStore.getCurrentUser();
    const profile = DataStore.getUserProfile(currentUser);
    if (profile) {
        if (profile.hasDiabetes === 'yes') {
            selectDiabetes('yes');
            if (profile.diabetesType) {
                selectType(profile.diabetesType);
            }
        }
    }
};

// 选择是否患病
function selectDiabetes(value) {
    hasDiabetes = value;
    const btnNo = document.getElementById('btnNo');
    const btnYes = document.getElementById('btnYes');
    const typeSection = document.getElementById('typeSection');

    if (value === 'no') {
        btnNo.className = 'p-4 border-2 border-blue-600 bg-blue-50 rounded-xl text-center transition';
        btnNo.querySelector('p').className = 'text-sm font-semibold text-blue-600';
        btnYes.className = 'p-4 border-2 border-gray-200 rounded-xl text-center transition hover:border-gray-300';
        btnYes.querySelector('p').className = 'text-sm font-semibold text-gray-700';
        typeSection.classList.add('hidden');
        diabetesType = '';
        document.getElementById('nextBtn').disabled = false;
    } else {
        btnYes.className = 'p-4 border-2 border-blue-600 bg-blue-50 rounded-xl text-center transition';
        btnYes.querySelector('p').className = 'text-sm font-semibold text-blue-600';
        btnNo.className = 'p-4 border-2 border-gray-200 rounded-xl text-center transition hover:border-gray-300';
        btnNo.querySelector('p').className = 'text-sm font-semibold text-gray-700';
        typeSection.classList.remove('hidden');
        document.getElementById('nextBtn').disabled = diabetesType === '';
    }
}

// 选择糖尿病类型
function selectType(type) {
    diabetesType = type;
    document.querySelectorAll('.type-btn').forEach(btn => {
        if (btn.dataset.type === type) {
            btn.className = 'w-full flex items-center p-3 border-2 border-blue-600 bg-blue-50 rounded-xl transition type-btn';
        } else {
            btn.className = 'w-full flex items-center p-3 border border-gray-200 rounded-xl hover:border-blue-500 hover:bg-blue-50 transition type-btn';
        }
    });
    document.getElementById('nextBtn').disabled = false;
}

// 下一步
async function goNext() {
    const tempData = { hasDiabetes: hasDiabetes, diabetesType: diabetesType };
    localStorage.setItem('da_temp_profile', JSON.stringify(tempData));

    // 不管是否患病，都进入健康信息填写页
    window.location.href = 'healthinfo.html';
}
