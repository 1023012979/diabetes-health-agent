/**
 * 健康工具页面脚本
 * 包含：BMI计算、体脂率计算、基础代谢率(BMR)、每日热量需求(TDEE)
 */

// 当前选中的Tab
let currentTab = 'bmi';

// 性别选择状态
let bfGender = 'male';
let bmrGender = 'male';
let tdeeGender = 'male';

window.onload = function () {
    switchTab('bmi');
    initFoodCategories();
    initExerciseCategories();
    renderFoodList(FOOD_DATABASE);
    renderExerciseList(EXERCISE_DATABASE);
    initGlucoseDate();
    renderGlucoseRecords();
};

// ========== Tab切换 ==========
function switchTab(tab) {
    currentTab = tab;
    // 隐藏所有面板
    document.querySelectorAll('.tool-panel').forEach(p => p.classList.add('hidden'));
    // 显示选中面板
    document.getElementById('panel-' + tab).classList.remove('hidden');
    // 更新Tab按钮样式
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.getElementById('tab-' + tab).classList.add('active');
}

// ========== BMI计算 ==========
function calcBMI() {
    const height = parseFloat(document.getElementById('bmi-height').value);
    const weight = parseFloat(document.getElementById('bmi-weight').value);

    if (!height || !weight || height <= 0 || weight <= 0) {
        Utils.showToast('请输入有效的身高和体重');
        return;
    }

    if (height < 50 || height > 250) {
        Utils.showToast('身高请输入50-250cm之间');
        return;
    }

    if (weight < 20 || weight > 300) {
        Utils.showToast('体重请输入20-300kg之间');
        return;
    }

    const heightM = height / 100;
    const bmi = weight / (heightM * heightM);
    const bmiRounded = bmi.toFixed(1);

    // 判断分类
    let category, color, advice;
    if (bmi < 18.5) {
        category = '偏瘦';
        color = 'text-blue-600';
        advice = '您的体重偏轻，建议适当增加营养摄入，均衡饮食，配合力量训练增加肌肉量。可以适当增加优质蛋白质（如鸡蛋、牛奶、鱼肉）和健康脂肪（如坚果、橄榄油）的摄入。';
    } else if (bmi < 24) {
        category = '正常';
        color = 'text-green-600';
        advice = '恭喜！您的体重在正常范围内。请继续保持健康的生活方式：均衡饮食、规律运动、充足睡眠。建议每周至少150分钟中等强度有氧运动，配合2次力量训练。';
    } else if (bmi < 28) {
        category = '超重';
        color = 'text-yellow-600';
        advice = '您的体重超重，建议适当控制饮食并增加运动。减少高热量、高脂肪、高糖食物的摄入，增加蔬菜和优质蛋白质。每周至少150分钟中等强度运动，如快走、游泳、骑自行车。目标是每周减重0.5-1kg。';
    } else if (bmi < 32) {
        category = '肥胖';
        color = 'text-orange-600';
        advice = '您已达到肥胖标准，糖尿病、高血压、心血管疾病风险增加。建议在医生或营养师指导下制定减重计划。严格控制总热量摄入，减少精制碳水和添加糖，增加膳食纤维。每周运动200分钟以上，必要时可考虑医学减重。';
    } else {
        category = '重度肥胖';
        color = 'text-red-600';
        advice = '您属于重度肥胖，多种慢性病风险显著增加。强烈建议尽快就医，在专业医生指导下进行综合减重治疗。可能需要药物干预甚至手术治疗。同时必须严格控制饮食，循序渐进增加运动，避免关节损伤。';
    }

    // 显示结果
    const resultDiv = document.getElementById('bmi-result');
    resultDiv.classList.remove('hidden');
    document.getElementById('bmi-value').textContent = bmiRounded;
    document.getElementById('bmi-value').className = 'text-5xl font-bold mb-1 ' + color;
    document.getElementById('bmi-category').textContent = category;
    document.getElementById('bmi-category').className = 'text-lg font-semibold ' + color;
    document.getElementById('bmi-advice').textContent = advice;

    // 滚动到结果
    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ========== 体脂率计算 ==========
function selectBFGender(gender) {
    bfGender = gender;
    document.getElementById('bf-gender-male').className = 'gender-btn flex-1 p-3 border-2 rounded-lg text-sm font-medium ' + 
        (gender === 'male' ? 'border-blue-600 bg-blue-50 text-blue-600' : 'border-gray-200 hover:border-gray-300');
    document.getElementById('bf-gender-female').className = 'gender-btn flex-1 p-3 border-2 rounded-lg text-sm font-medium ' + 
        (gender === 'female' ? 'border-pink-600 bg-pink-50 text-pink-600' : 'border-gray-200 hover:border-gray-300');
}

function calcBodyFat() {
    const age = parseFloat(document.getElementById('bf-age').value);
    const height = parseFloat(document.getElementById('bf-height').value);
    const weight = parseFloat(document.getElementById('bf-weight').value);
    const waist = parseFloat(document.getElementById('bf-waist').value);

    if (!age || !height || !weight || !waist) {
        Utils.showToast('请填写所有信息');
        return;
    }

    if (age < 10 || age > 100) {
        Utils.showToast('年龄请输入10-100岁之间');
        return;
    }

    // 计算BMI
    const heightM = height / 100;
    const bmi = weight / (heightM * heightM);

    // 使用美国海军体脂率公式（简化版，基于BMI和年龄）
    // 男性：体脂率 = 1.20×BMI + 0.23×年龄 - 16.2
    // 女性：体脂率 = 1.20×BMI + 0.23×年龄 - 5.4
    let bodyFat;
    if (bfGender === 'male') {
        bodyFat = 1.20 * bmi + 0.23 * age - 16.2;
    } else {
        bodyFat = 1.20 * bmi + 0.23 * age - 5.4;
    }

    bodyFat = Math.max(2, Math.min(60, bodyFat)); // 合理范围限制
    const bodyFatRounded = bodyFat.toFixed(1);

    // 脂肪重量和瘦体重
    const fatMass = (weight * bodyFat / 100).toFixed(1);
    const leanMass = (weight - fatMass).toFixed(1);

    // 判断分类
    let category, color, advice;
    if (bfGender === 'male') {
        if (bodyFat < 10) {
            category = '体脂偏低';
            color = 'text-blue-600';
            advice = '您的体脂率偏低。男性必要体脂率约为2-5%，过低可能影响激素水平和免疫力。建议适当增加营养摄入，配合力量训练增加肌肉量，而不是单纯追求低体脂。';
        } else if (bodyFat < 20) {
            category = '体脂正常';
            color = 'text-green-600';
            advice = '恭喜！您的体脂率在健康范围内。男性正常体脂率为10-20%。请继续保持健康的生活方式，均衡饮食配合规律运动，维持当前的体脂水平。';
        } else if (bodyFat < 25) {
            category = '体脂偏高';
            color = 'text-yellow-600';
            advice = '您的体脂率略高。建议适当减少高热量、高脂肪食物摄入，增加有氧运动（如快走、慢跑、游泳），每周至少150分钟。同时配合力量训练增加肌肉量，提高基础代谢。';
        } else {
            category = '体脂肥胖';
            color = 'text-red-600';
            advice = '您的体脂率过高，心血管疾病和糖尿病风险增加。建议在医生或营养师指导下制定减脂计划。严格控制总热量，减少精制碳水和添加糖，增加膳食纤维和优质蛋白。每周运动200分钟以上，必要时可考虑医学干预。';
        }
    } else {
        if (bodyFat < 18) {
            category = '体脂偏低';
            color = 'text-blue-600';
            advice = '您的体脂率偏低。女性必要体脂率约为10-13%，过低可能影响月经和生育功能。建议适当增加营养摄入，不要过度节食，配合力量训练增加肌肉量。';
        } else if (bodyFat < 28) {
            category = '体脂正常';
            color = 'text-green-600';
            advice = '恭喜！您的体脂率在健康范围内。女性正常体脂率为18-28%。请继续保持健康的生活方式，均衡饮食配合规律运动，维持当前的体脂水平。';
        } else if (bodyFat < 33) {
            category = '体脂偏高';
            color = 'text-yellow-600';
            advice = '您的体脂率略高。建议适当减少高热量、高脂肪食物摄入，增加有氧运动（如快走、慢跑、游泳、瑜伽），每周至少150分钟。同时配合力量训练，提高基础代谢。';
        } else {
            category = '体脂肥胖';
            color = 'text-red-600';
            advice = '您的体脂率过高，心血管疾病和糖尿病风险增加。建议在医生或营养师指导下制定减脂计划。严格控制总热量，减少精制碳水和添加糖，增加膳食纤维和优质蛋白。每周运动200分钟以上。';
        }
    }

    // 显示结果
    const resultDiv = document.getElementById('bf-result');
    resultDiv.classList.remove('hidden');
    document.getElementById('bf-value').textContent = bodyFatRounded + '%';
    document.getElementById('bf-category').textContent = category;
    document.getElementById('bf-category').className = 'text-lg font-semibold ' + color;
    document.getElementById('bf-fat-mass').textContent = fatMass + ' kg';
    document.getElementById('bf-lean-mass').textContent = leanMass + ' kg';
    document.getElementById('bf-advice').textContent = advice;

    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ========== 基础代谢率计算 ==========
function selectBMRGender(gender) {
    bmrGender = gender;
    document.getElementById('bmr-gender-male').className = 'gender-btn flex-1 p-3 border-2 rounded-lg text-sm font-medium ' + 
        (gender === 'male' ? 'border-orange-600 bg-orange-50 text-orange-600' : 'border-gray-200 hover:border-gray-300');
    document.getElementById('bmr-gender-female').className = 'gender-btn flex-1 p-3 border-2 rounded-lg text-sm font-medium ' + 
        (gender === 'female' ? 'border-pink-600 bg-pink-50 text-pink-600' : 'border-gray-200 hover:border-gray-300');
}

function calcBMR() {
    const age = parseFloat(document.getElementById('bmr-age').value);
    const height = parseFloat(document.getElementById('bmr-height').value);
    const weight = parseFloat(document.getElementById('bmr-weight').value);

    if (!age || !height || !weight) {
        Utils.showToast('请填写所有信息');
        return;
    }

    if (age < 10 || age > 100) {
        Utils.showToast('年龄请输入10-100岁之间');
        return;
    }

    // Mifflin-St Jeor公式
    // 男性：BMR = 10×体重 + 6.25×身高 - 5×年龄 + 5
    // 女性：BMR = 10×体重 + 6.25×身高 - 5×年龄 - 161
    let bmr;
    if (bmrGender === 'male') {
        bmr = 10 * weight + 6.25 * height - 5 * age + 5;
    } else {
        bmr = 10 * weight + 6.25 * height - 5 * age - 161;
    }

    const bmrRounded = Math.round(bmr);

    // 显示结果
    const resultDiv = document.getElementById('bmr-result');
    resultDiv.classList.remove('hidden');
    document.getElementById('bmr-value').textContent = bmrRounded;

    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ========== 每日热量需求计算 ==========
function selectTDEEGender(gender) {
    tdeeGender = gender;
    document.getElementById('tdee-gender-male').className = 'gender-btn flex-1 p-3 border-2 rounded-lg text-sm font-medium ' + 
        (gender === 'male' ? 'border-green-600 bg-green-50 text-green-600' : 'border-gray-200 hover:border-gray-300');
    document.getElementById('tdee-gender-female').className = 'gender-btn flex-1 p-3 border-2 rounded-lg text-sm font-medium ' + 
        (gender === 'female' ? 'border-pink-600 bg-pink-50 text-pink-600' : 'border-gray-200 hover:border-gray-300');
}

function calcTDEE() {
    const age = parseFloat(document.getElementById('tdee-age').value);
    const height = parseFloat(document.getElementById('tdee-height').value);
    const weight = parseFloat(document.getElementById('tdee-weight').value);
    const activity = parseFloat(document.querySelector('input[name="activity"]:checked').value);

    if (!age || !height || !weight) {
        Utils.showToast('请填写所有信息');
        return;
    }

    if (age < 10 || age > 100) {
        Utils.showToast('年龄请输入10-100岁之间');
        return;
    }

    // 先算BMR
    let bmr;
    if (tdeeGender === 'male') {
        bmr = 10 * weight + 6.25 * height - 5 * age + 5;
    } else {
        bmr = 10 * weight + 6.25 * height - 5 * age - 161;
    }

    // TDEE = BMR × 活动系数
    const tdee = bmr * activity;
    const tdeeRounded = Math.round(tdee);

    // 减脂/维持/增肌热量
    const cutCalories = Math.round(tdeeRounded - 500);
    const maintainCalories = tdeeRounded;
    const bulkCalories = Math.round(tdeeRounded + 300);

    // 建议
    let activityText;
    if (activity === 1.2) activityText = '久坐不动';
    else if (activity === 1.375) activityText = '轻度活动';
    else if (activity === 1.55) activityText = '中度活动';
    else if (activity === 1.725) activityText = '重度活动';
    else activityText = '极重度活动';

    const advice = `根据您的信息（${tdeeGender === 'male' ? '男性' : '女性'}，${age}岁，${height}cm，${weight}kg，${activityText}），您的基础代谢约为 ${Math.round(bmr)} 千卡/天，每日总热量消耗约为 ${tdeeRounded} 千卡/天。\n\n如果目标是减脂，建议每日摄入 ${cutCalories} 千卡（减少500千卡），每周可减重约0.5kg。如果目标是维持体重，建议每日摄入 ${maintainCalories} 千卡。如果目标是增肌，建议每日摄入 ${bulkCalories} 千卡（增加300千卡），配合力量训练。\n\n注意：以上为估算值，实际需求因人而异。建议根据体重变化动态调整饮食方案。糖尿病患者请在医生或营养师指导下制定饮食计划。`;

    // 显示结果
    const resultDiv = document.getElementById('tdee-result');
    resultDiv.classList.remove('hidden');
    document.getElementById('tdee-value').textContent = tdeeRounded;
    document.getElementById('tdee-cut').textContent = cutCalories;
    document.getElementById('tdee-maintain').textContent = maintainCalories;
    document.getElementById('tdee-bulk').textContent = bulkCalories;
    document.getElementById('tdee-advice').textContent = advice;

    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}


// ========== 饮食热量查询 ==========
let currentFoodCategory = '全部';
let selectedFood = null;

function initFoodCategories() {
    const container = document.getElementById('food-categories');
    if (!container) return;
    container.innerHTML = FOOD_CATEGORIES.map(cat => 
        `<button onclick="filterFood('${cat}')" class="food-cat-btn px-3 py-1 rounded-full text-xs ${cat === '全部' ? 'bg-green-600 text-white' : 'bg-gray-100 text-gray-600'}">${cat}</button>`
    ).join('');
}

function filterFood(category) {
    currentFoodCategory = category;
    document.querySelectorAll('.food-cat-btn').forEach(btn => {
        if (btn.textContent === category) {
            btn.className = 'food-cat-btn px-3 py-1 rounded-full text-xs bg-green-600 text-white';
        } else {
            btn.className = 'food-cat-btn px-3 py-1 rounded-full text-xs bg-gray-100 text-gray-600';
        }
    });
    searchFood();
}

function searchFood() {
    const keyword = document.getElementById('food-search').value.toLowerCase();
    let filtered = FOOD_DATABASE;
    if (currentFoodCategory !== '全部') {
        filtered = filtered.filter(f => f.category === currentFoodCategory);
    }
    if (keyword) {
        filtered = filtered.filter(f => f.name.toLowerCase().includes(keyword));
    }
    renderFoodList(filtered);
}

function renderFoodList(foods) {
    const container = document.getElementById('food-list');
    if (!container) return;
    if (foods.length === 0) {
        container.innerHTML = '<div class="text-center py-8 text-gray-400"><i class="fas fa-search text-4xl mb-2"></i><p class="text-sm">未找到相关食物</p></div>';
        return;
    }
    container.innerHTML = foods.map((food, idx) => `
        <div class="bg-white rounded-lg p-3 shadow-sm cursor-pointer hover:shadow-md transition" onclick="selectFoodItem(${FOOD_DATABASE.indexOf(food)})">
            <div class="flex items-center justify-between">
                <div>
                    <div class="text-sm font-medium text-gray-800">${food.name}</div>
                    <div class="text-xs text-gray-500">${food.category} · 每100g</div>
                </div>
                <div class="text-right">
                    <div class="text-lg font-bold text-green-600">${food.calories}</div>
                    <div class="text-xs text-gray-500">千卡</div>
                </div>
            </div>
        </div>
    `).join('');
}

function selectFoodItem(index) {
    selectedFood = FOOD_DATABASE[index];
    const amount = parseFloat(document.getElementById('food-amount').value) || 100;
    const ratio = amount / 100;
    
    document.getElementById('food-detail').classList.remove('hidden');
    document.getElementById('food-detail-name').textContent = selectedFood.name;
    document.getElementById('food-detail-calories').textContent = Math.round(selectedFood.calories * ratio);
    document.getElementById('food-detail-amount').textContent = amount + 'g';
    document.getElementById('food-detail-protein').textContent = (selectedFood.protein * ratio).toFixed(1) + 'g';
    document.getElementById('food-detail-fat').textContent = (selectedFood.fat * ratio).toFixed(1) + 'g';
    document.getElementById('food-detail-carbs').textContent = (selectedFood.carbs * ratio).toFixed(1) + 'g';
    
    document.getElementById('food-detail').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ========== 运动消耗计算器 ==========
let currentExerciseCategory = '全部';
let selectedExercise = null;

function initExerciseCategories() {
    const container = document.getElementById('exercise-categories');
    if (!container) return;
    container.innerHTML = EXERCISE_CATEGORIES.map(cat => 
        `<button onclick="filterExercise('${cat}')" class="exercise-cat-btn px-3 py-1 rounded-full text-xs ${cat === '全部' ? 'bg-orange-600 text-white' : 'bg-gray-100 text-gray-600'}">${cat}</button>`
    ).join('');
}

function filterExercise(category) {
    currentExerciseCategory = category;
    document.querySelectorAll('.exercise-cat-btn').forEach(btn => {
        if (btn.textContent === category) {
            btn.className = 'exercise-cat-btn px-3 py-1 rounded-full text-xs bg-orange-600 text-white';
        } else {
            btn.className = 'exercise-cat-btn px-3 py-1 rounded-full text-xs bg-gray-100 text-gray-600';
        }
    });
    searchExercise();
}

function searchExercise() {
    const keyword = document.getElementById('exercise-search').value.toLowerCase();
    let filtered = EXERCISE_DATABASE;
    if (currentExerciseCategory !== '全部') {
        filtered = filtered.filter(e => e.category === currentExerciseCategory);
    }
    if (keyword) {
        filtered = filtered.filter(e => e.name.toLowerCase().includes(keyword));
    }
    renderExerciseList(filtered);
}

function renderExerciseList(exercises) {
    const container = document.getElementById('exercise-list');
    if (!container) return;
    if (exercises.length === 0) {
        container.innerHTML = '<div class="text-center py-8 text-gray-400"><i class="fas fa-search text-4xl mb-2"></i><p class="text-sm">未找到相关运动</p></div>';
        return;
    }
    container.innerHTML = exercises.map((ex, idx) => `
        <div class="bg-white rounded-lg p-3 shadow-sm cursor-pointer hover:shadow-md transition" onclick="selectExerciseItem(${EXERCISE_DATABASE.indexOf(ex)})">
            <div class="flex items-center justify-between">
                <div>
                    <div class="text-sm font-medium text-gray-800">${ex.name}</div>
                    <div class="text-xs text-gray-500">${ex.category} · MET ${ex.met}</div>
                </div>
                <i class="fas fa-chevron-right text-gray-300"></i>
            </div>
        </div>
    `).join('');
}

function selectExerciseItem(index) {
    selectedExercise = EXERCISE_DATABASE[index];
    const weight = parseFloat(document.getElementById('exercise-weight').value);
    const duration = parseFloat(document.getElementById('exercise-duration').value) || 30;
    
    if (!weight || weight <= 0) {
        Utils.showToast('请输入有效的体重');
        return;
    }
    
    // 消耗热量 = 体重(kg) × MET值 × 时间(小时)
    const calories = weight * selectedExercise.met * (duration / 60);
    
    document.getElementById('exercise-result').classList.remove('hidden');
    document.getElementById('exercise-result-name').textContent = selectedExercise.name;
    document.getElementById('exercise-result-calories').textContent = Math.round(calories);
    document.getElementById('exercise-result-weight').textContent = weight + 'kg';
    document.getElementById('exercise-result-duration').textContent = duration + '分钟';
    document.getElementById('exercise-result-met').textContent = selectedExercise.met;
    
    document.getElementById('exercise-result').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ========== 血糖记录与趋势分析 ==========
const GLUCOSE_STORAGE_KEY = 'diabetes_glucose_records';

function initGlucoseDate() {
    const dateInput = document.getElementById('glucose-date');
    const timeInput = document.getElementById('glucose-time');
    if (dateInput) {
        const now = new Date();
        dateInput.value = now.toISOString().split('T')[0];
    }
    if (timeInput) {
        const now = new Date();
        timeInput.value = now.toTimeString().slice(0, 5);
    }
}

function getGlucoseRecords() {
    try {
        const data = localStorage.getItem(GLUCOSE_STORAGE_KEY);
        return data ? JSON.parse(data) : [];
    } catch (e) {
        return [];
    }
}

function saveGlucoseRecords(records) {
    localStorage.setItem(GLUCOSE_STORAGE_KEY, JSON.stringify(records));
}

function addGlucoseRecord() {
    const date = document.getElementById('glucose-date').value;
    const time = document.getElementById('glucose-time').value;
    const value = parseFloat(document.getElementById('glucose-value').value);
    const type = document.getElementById('glucose-type').value;
    
    if (!date || !time) {
        Utils.showToast('请选择日期和时间');
        return;
    }
    if (!value || value <= 0) {
        Utils.showToast('请输入有效的血糖值');
        return;
    }
    if (value < 2 || value > 30) {
        Utils.showToast('血糖值请输入2-30 mmol/L之间');
        return;
    }
    
    const records = getGlucoseRecords();
    records.push({
        id: Date.now(),
        date: date,
        time: time,
        value: value,
        type: type
    });
    // 按日期时间降序排列
    records.sort((a, b) => (b.date + b.time).localeCompare(a.date + a.time));
    saveGlucoseRecords(records);
    
    // 清空输入
    document.getElementById('glucose-value').value = '';
    
    Utils.showToast('血糖记录已添加');
    renderGlucoseRecords();
}

function deleteGlucoseRecord(id) {
    let records = getGlucoseRecords();
    records = records.filter(r => r.id !== id);
    saveGlucoseRecords(records);
    renderGlucoseRecords();
    Utils.showToast('记录已删除');
}

function clearGlucoseRecords() {
    if (confirm('确定要清空所有血糖记录吗？')) {
        localStorage.removeItem(GLUCOSE_STORAGE_KEY);
        renderGlucoseRecords();
        Utils.showToast('已清空所有记录');
    }
}

function renderGlucoseRecords() {
    const records = getGlucoseRecords();
    const container = document.getElementById('glucose-list');
    if (!container) return;
    
    if (records.length === 0) {
        container.innerHTML = '<div class="text-center py-8 text-gray-400"><i class="fas fa-clipboard-list text-4xl mb-2"></i><p class="text-sm">暂无血糖记录</p></div>';
    } else {
        container.innerHTML = records.slice(0, 20).map(r => {
            let colorClass = 'text-green-600';
            if (r.value < 3.9) colorClass = 'text-blue-600';
            else if (r.value > 7.0 && r.type === '空腹') colorClass = 'text-red-600';
            else if (r.value > 11.1) colorClass = 'text-red-600';
            else if (r.value > 7.8) colorClass = 'text-yellow-600';
            
            return `
            <div class="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div class="flex items-center">
                    <div class="w-2 h-2 rounded-full ${r.value > 7.0 ? 'bg-red-500' : 'bg-green-500'} mr-3"></div>
                    <div>
                        <div class="text-sm font-medium ${colorClass}">${r.value} mmol/L</div>
                        <div class="text-xs text-gray-500">${r.date} ${r.time} · ${r.type}</div>
                    </div>
                </div>
                <button onclick="deleteGlucoseRecord(${r.id})" class="text-gray-400 hover:text-red-500">
                    <i class="fas fa-trash text-sm"></i>
                </button>
            </div>`;
        }).join('');
    }
    
    // 更新统计和图表
    updateGlucoseStats(records);
    drawGlucoseChart(records);
}

function updateGlucoseStats(records) {
    if (records.length === 0) {
        document.getElementById('glucose-avg').textContent = '--';
        document.getElementById('glucose-min').textContent = '--';
        document.getElementById('glucose-max').textContent = '--';
        return;
    }
    
    // 最近7天的记录
    const sevenDaysAgo = new Date();
    sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
    const recentRecords = records.filter(r => new Date(r.date) >= sevenDaysAgo);
    
    if (recentRecords.length === 0) {
        document.getElementById('glucose-avg').textContent = '--';
        document.getElementById('glucose-min').textContent = '--';
        document.getElementById('glucose-max').textContent = '--';
        return;
    }
    
    const values = recentRecords.map(r => r.value);
    const avg = (values.reduce((a, b) => a + b, 0) / values.length).toFixed(1);
    const min = Math.min(...values).toFixed(1);
    const max = Math.max(...values).toFixed(1);
    
    document.getElementById('glucose-avg').textContent = avg;
    document.getElementById('glucose-min').textContent = min;
    document.getElementById('glucose-max').textContent = max;
}

function drawGlucoseChart(records) {
    const canvas = document.getElementById('glucoseCanvas');
    const noData = document.getElementById('glucose-no-data');
    if (!canvas) return;
    
    if (records.length === 0) {
        canvas.style.display = 'none';
        if (noData) noData.style.display = 'block';
        return;
    }
    
    canvas.style.display = 'block';
    if (noData) noData.style.display = 'none';
    
    const ctx = canvas.getContext('2d');
    const container = document.getElementById('glucose-chart');
    const width = container.clientWidth;
    const height = 200;
    canvas.width = width;
    canvas.height = height;
    
    // 取最近14条记录，按时间升序
    const chartData = records.slice(0, 14).reverse();
    const values = chartData.map(r => r.value);
    const minVal = Math.min(...values, 3) - 1;
    const maxVal = Math.max(...values, 10) + 1;
    
    const padding = { top: 20, right: 20, bottom: 30, left: 40 };
    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;
    
    // 清空
    ctx.clearRect(0, 0, width, height);
    
    // 绘制网格线
    ctx.strokeStyle = '#f0f0f0';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
        const y = padding.top + (chartHeight / 4) * i;
        ctx.beginPath();
        ctx.moveTo(padding.left, y);
        ctx.lineTo(width - padding.right, y);
        ctx.stroke();
        
        // Y轴标签
        const val = maxVal - ((maxVal - minVal) / 4) * i;
        ctx.fillStyle = '#999';
        ctx.font = '10px sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText(val.toFixed(0), padding.left - 5, y + 3);
    }
    
    // 绘制正常范围（空腹3.9-6.1，餐后<7.8）
    ctx.fillStyle = 'rgba(34, 197, 94, 0.1)';
    const normalTop = padding.top + chartHeight * ((maxVal - 7.8) / (maxVal - minVal));
    const normalBottom = padding.top + chartHeight * ((maxVal - 3.9) / (maxVal - minVal));
    ctx.fillRect(padding.left, normalTop, chartWidth, normalBottom - normalTop);
    
    // 绘制折线
    ctx.strokeStyle = '#EF4444';
    ctx.lineWidth = 2;
    ctx.beginPath();
    chartData.forEach((r, i) => {
        const x = padding.left + (chartWidth / (chartData.length - 1 || 1)) * i;
        const y = padding.top + chartHeight * ((maxVal - r.value) / (maxVal - minVal));
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    });
    ctx.stroke();
    
    // 绘制数据点
    chartData.forEach((r, i) => {
        const x = padding.left + (chartWidth / (chartData.length - 1 || 1)) * i;
        const y = padding.top + chartHeight * ((maxVal - r.value) / (maxVal - minVal));
        
        ctx.fillStyle = r.value > 7.0 ? '#EF4444' : '#22C55E';
        ctx.beginPath();
        ctx.arc(x, y, 4, 0, Math.PI * 2);
        ctx.fill();
        
        // X轴标签（日期）
        if (i % 2 === 0 || chartData.length <= 7) {
            ctx.fillStyle = '#999';
            ctx.font = '9px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(r.date.slice(5), x, height - 10);
        }
    });
}
