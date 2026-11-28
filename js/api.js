/**
 * API接口封装
 * 支持三种模式，通过 js/config.js 中的 CONFIG.mode 切换：
 * - mock:    纯前端模拟数据（无需后端）
 * - backend: 本地 Flask 后端（python app.py）
 * - dify:    直接调用 Dify API
 */

const API = {
    // ========== 通用请求方法 ==========
    async _request(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
                ...options
            });
            return await response.json();
        } catch (e) {
            console.error('请求失败:', e);
            return { success: false, error: e.message };
        }
    },

    async _post(url, data) {
        return this._request(url, { method: 'POST', body: JSON.stringify(data) });
    },

    async _get(url) {
        return this._request(url);
    },

    // ========== Dify API 调用（mode=dify） ==========
    async callChatApp(apiKey, query, conversationId = '', inputs = {}) {
        try {
            const response = await fetch(`${CONFIG.difyApiBase}/chat-messages`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${apiKey}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({ inputs, query, response_mode: 'blocking', conversation_id: conversationId, user: 'web_user' })
            });
            const data = await response.json();
            return { success: true, data: { answer: data.answer, conversationId: data.conversation_id } };
        } catch (error) {
            return { success: false, error: error.message };
        }
    },

    async callWorkflow(apiKey, inputs) {
        try {
            const response = await fetch(`${CONFIG.difyApiBase}/workflows/run`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${apiKey}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({ inputs, response_mode: 'blocking', user: 'web_user' })
            });
            const data = await response.json();
            return { success: true, data: data.data?.outputs || data.data || {} };
        } catch (error) {
            return { success: false, error: error.message };
        }
    },

    // ========== 首页数据 ==========
    async getHomeData() {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._get(`${CONFIG.backendBase}/home`);
        }
        // mock / dify 都用本地静态数据
        return new Promise(resolve => setTimeout(() => resolve({
            success: true,
            data: {
                banners: MockData.banners,
                doctors: MockData.doctors,
                articles: MockData.articles,
                diabetesTypes: MockData.diabetesTypes
            }
        }), 300));
    },

    async getArticleDetail(id) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._get(`${CONFIG.backendBase}/article/${id}`);
        }
        return new Promise(resolve => setTimeout(() => {
            resolve({ success: true, data: MockData.articles.find(a => a.id == id) });
        }, 200));
    },

    async getDiabetesTypeDetail(id) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._get(`${CONFIG.backendBase}/diabetes-type/${id}`);
        }
        return new Promise(resolve => setTimeout(() => {
            resolve({ success: true, data: MockData.diabetesTypes.find(t => t.id == id) });
        }, 200));
    },

    // ========== 用户认证 ==========
    async login(username, password) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._post(`${CONFIG.backendBase}/auth/login`, { username, password });
        }
        // mock 模式
        return new Promise(resolve => setTimeout(() => {
            const users = JSON.parse(localStorage.getItem('da_users') || '{}');
            if (users[username] && users[username].password === password) {
                localStorage.setItem('currentUser', username);
                localStorage.setItem('da_current_user', username);
                resolve({ success: true, data: { username, role: users[username].role || 'user' } });
            } else if (username === 'user' && password === 'user123') {
                localStorage.setItem('currentUser', username);
                localStorage.setItem('da_current_user', username);
                resolve({ success: true, data: { username, role: 'user' } });
            } else if (username === 'admin' && password === 'admin123') {
                localStorage.setItem('currentUser', username);
                localStorage.setItem('da_current_user', username);
                resolve({ success: true, data: { username, role: 'admin' } });
            } else {
                resolve({ success: false, error: '用户名或密码错误' });
            }
        }, 500));
    },

    async register(username, password) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._post(`${CONFIG.backendBase}/auth/register`, { username, password });
        }
        return new Promise(resolve => setTimeout(() => {
            const users = JSON.parse(localStorage.getItem('da_users') || '{}');
            if (users[username]) {
                resolve({ success: false, error: '用户名已存在' });
            } else {
                users[username] = { password, role: 'user' };
                localStorage.setItem('da_users', JSON.stringify(users));
                resolve({ success: true, message: '注册成功' });
            }
        }, 500));
    },

    // ========== 健康档案 ==========
    async getProfile(username) {
        if (CONFIG.mode === 'backend') {
            return this._get(`${CONFIG.backendBase}/profile/${username}`);
        }
        return new Promise(resolve => setTimeout(() => {
            const profiles = JSON.parse(localStorage.getItem('da_profiles') || '{}');
            resolve({ success: true, data: profiles[username] || null });
        }, 300));
    },

    async saveProfile(username, profile) {
        if (CONFIG.mode === 'backend') {
            return this._post(`${CONFIG.backendBase}/profile/${username}`, profile);
        }
        return new Promise(resolve => setTimeout(() => {
            const profiles = JSON.parse(localStorage.getItem('da_profiles') || '{}');
            profiles[username] = profile;
            localStorage.setItem('da_profiles', JSON.stringify(profiles));
            resolve({ success: true, message: '保存成功' });
        }, 300));
    },

    // ========== 风险评估 ==========
    async assessDiabetesRisk(info) {
        if (CONFIG.mode === 'backend') {
            return this._post(`${CONFIG.backendBase}/assess`, info);
        }
        if (CONFIG.mode === 'dify') {
            const currentUser = (typeof DataStore !== 'undefined' && DataStore.getCurrentUser()) ? DataStore.getCurrentUser() : 'web_user';
            const num = v => (v === '' || v === null || v === undefined) ? 0 : v;
            const result = await this.callWorkflow(CONFIG.apiKeys.riskAssessment, {
                username: currentUser,
                age: info.age, gender: info.gender, height: info.height, weight: info.weight,
                waistline: num(info.waistline), systolic_pressure: num(info.systolicPressure), family_history: info.familyHistory,
                fasting_blood_glucose: num(info.fastingBloodGlucose), exercise_frequency: num(info.exerciseFrequency), smoking: info.smoking
            });
            if (result.success) {
                const o = result.data;
                return { success: true, data: {
                    score: o.score ?? 0, riskLevel: o.risk_level || '未知', riskDesc: o.risk_desc || '',
                    advice: o.advice || '', bmi: o.bmi || (info.weight / ((info.height / 100) ** 2)).toFixed(1),
                    glucoseLevel: o.glucose_level || '', needDoctor: o.need_doctor || 'no',
                    doctorTip: o.doctor_tip || '', cdsrScore: o.cdsr_score ?? null,
                    totalScore: o.total_score ?? null, lifestyleAdj: o.lifestyle_adj ?? 0,
                    waistlineFinal: o.waistline_final || null,
                    pressureFinal: o.pressure_final || null,
                    riskFactors: o.risk_factors || ''
                } };
            }
        }
        // mock 模式：本地算法
        return new Promise(resolve => setTimeout(() => resolve(this._calcRiskScore(info)), 800));
    },

    _calcRiskScore(info) {
        let score = 0;
        const { age, gender, height, weight, waistline, systolicPressure, familyHistory } = info;
        const ageNum = parseInt(age);
        if (ageNum >= 20 && ageNum <= 24) score += 0;
        else if (ageNum >= 25 && ageNum <= 34) score += 4;
        else if (ageNum >= 35 && ageNum <= 39) score += 8;
        else if (ageNum >= 40 && ageNum <= 44) score += 11;
        else if (ageNum >= 45 && ageNum <= 49) score += 12;
        else if (ageNum >= 50 && ageNum <= 54) score += 13;
        else if (ageNum >= 55 && ageNum <= 59) score += 15;
        else if (ageNum >= 60 && ageNum <= 64) score += 16;
        else if (ageNum >= 65 && ageNum <= 74) score += 18;

        const bmi = weight / ((height / 100) ** 2);
        if (bmi < 22.0) score += 0;
        else if (bmi < 24.0) score += 1;
        else if (bmi < 30.0) score += 3;
        else score += 5;

        if (waistline) {
            const w = parseFloat(waistline);
            if (gender === 'male') {
                if (w < 75) score += 0; else if (w < 80) score += 3; else if (w < 85) score += 5;
                else if (w < 90) score += 7; else if (w < 95) score += 8; else score += 10;
            } else {
                if (w < 70) score += 0; else if (w < 75) score += 3; else if (w < 80) score += 5;
                else if (w < 85) score += 7; else if (w < 90) score += 8; else score += 10;
            }
        }
        if (systolicPressure) {
            const p = parseFloat(systolicPressure);
            if (p < 110) score += 0; else if (p < 120) score += 1; else if (p < 130) score += 3;
            else if (p < 140) score += 6; else if (p < 150) score += 7; else if (p < 160) score += 8; else score += 10;
        }
        if (familyHistory === 'yes') score += 6;
        if (gender === 'male') score += 2;

        let riskLevel, riskDesc, advice;
        if (score >= 25) {
            riskLevel = '高风险'; riskDesc = '您的糖尿病风险评分较高，建议尽快到医院进行进一步检查。';
            advice = '1. 立即就医，进行口服葡萄糖耐量试验（OGTT）\n2. 严格控制饮食，减少高糖高脂食物摄入\n3. 增加运动量，每周至少150分钟中等强度运动\n4. 控制体重，如超重建议减重5-10%\n5. 定期监测血糖，密切关注血糖变化';
        } else if (score >= 15) {
            riskLevel = '中风险'; riskDesc = '您的糖尿病风险评分中等，需要注意生活方式的调整。';
            advice = '1. 改善饮食习惯，控制总热量摄入\n2. 增加日常活动量，避免久坐\n3. 保持健康体重，避免腹型肥胖\n4. 每半年检查一次空腹血糖和糖化血红蛋白\n5. 学习糖尿病相关知识，提高健康意识';
        } else {
            riskLevel = '低风险'; riskDesc = '您的糖尿病风险评分较低，继续保持健康的生活方式。';
            advice = '1. 保持均衡饮食，多吃蔬菜水果\n2. 坚持规律运动，每周至少150分钟\n3. 保持良好作息，避免熬夜\n4. 每年进行一次健康体检\n5. 保持积极乐观的心态';
        }
        return { success: true, data: { score, riskLevel, riskDesc, advice, bmi: bmi.toFixed(1) } };
    },

    // ========== 生活方案 ==========
    async getLifePlan(userInfo) {
        if (CONFIG.mode === 'backend') {
            return this._post(`${CONFIG.backendBase}/plan`, userInfo);
        }
        if (CONFIG.mode === 'dify') {
            const currentUser = (typeof DataStore !== 'undefined' && DataStore.getCurrentUser()) ? DataStore.getCurrentUser() : 'web_user';
            const cnGender = userInfo.gender === 'male' ? '男' : '女';
            const bmiVal = userInfo.bmi || (userInfo.weight && userInfo.height ? (userInfo.weight / Math.pow(userInfo.height/100, 2)).toFixed(1) : 22);
            // 糖尿病类型映射（Dify枚举里数字和型之间有空格）
            const typeMap = {
                '1型糖尿病': '1 型糖尿病',
                '2型糖尿病': '2 型糖尿病',
                '妊娠糖尿病': '妊娠糖尿病',
                '糖耐量异常': '糖耐量异常',
                '健康人': '健康人'
            };
            const rawType = userInfo.diabetesType || '健康人';
            const diseaseType = typeMap[rawType] || (userInfo.hasDiabetes === 'yes' ? '2 型糖尿病' : '健康人');
            const result = await this.callWorkflow(CONFIG.apiKeys.planGenerator, {
                username: currentUser,
                age: userInfo.age,
                gender: cnGender,
                bmi: parseFloat(bmiVal),
                risk_level: userInfo.riskLevel || '低风险',
                disease_type: diseaseType
            });
            if (result.success) {
                const o = result.data;
                let planText = o.plan || o.text || o.diet || '';
                planText = planText.replace(/<think>[\s\S]*?<\/think>/g, '').trim();
                let dietText = planText, exerciseText = '';
                const splitMatch = planText.match(/二[、.]\s*每周运动|二[、.]\s*运动方案|##\s*运动/);
                if (splitMatch && splitMatch.index > 50) {
                    dietText = planText.slice(0, splitMatch.index).trim();
                    exerciseText = planText.slice(splitMatch.index).trim();
                }
                return { success: true, data: {
                    diet: dietText || MockData.lifePlans.diet,
                    exercise: exerciseText || MockData.lifePlans.exercise,
                    tips: o.tips || ['请遵循医嘱']
                } };
            }
            console.error('Dify方案生成失败:', result.error);
            return { success: false, error: result.error || 'Dify调用失败' };
        }
        return new Promise(resolve => setTimeout(() => resolve({
            success: true,
            data: {
                diet: MockData.lifePlans.diet,
                exercise: MockData.lifePlans.exercise,
                tips: ['控制每日总热量摄入，保持健康体重', '选择低升糖指数食物，少食多餐', '规律运动，每周至少150分钟中等强度运动', '定期监测血糖，做好记录', '保持良好心态，避免焦虑和压力']
            }
        }), 500));
    },

    // 获取用户最新方案
    async getPlan(username) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._get(`${CONFIG.backendBase}/plan/${username}`);
        }
        // mock模式从localStorage获取
        return new Promise(resolve => setTimeout(() => {
            const savedPlan = localStorage.getItem('da_life_plan');
            resolve({ success: true, data: savedPlan ? JSON.parse(savedPlan) : null });
        }, 200));
    },

    // ========== 打卡 ==========
    async doCheckin(username, date, type) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._post(`${CONFIG.backendBase}/checkin`, { username, date, type });
        }
        return new Promise(resolve => setTimeout(() => {
            const key = `da_checkin_${username}_${date}`;
            const list = JSON.parse(localStorage.getItem(key) || '[]');
            if (list.includes(type)) {
                resolve({ success: false, error: '今日已打卡' });
            } else {
                list.push(type);
                localStorage.setItem(key, JSON.stringify(list));
                resolve({ success: true, message: '打卡成功' });
            }
        }, 200));
    },

    async cancelCheckin(username, date, type) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._post(`${CONFIG.backendBase}/checkin/cancel`, { username, date, type });
        }
        return new Promise(resolve => setTimeout(() => {
            const key = `da_checkin_${username}_${date}`;
            let list = JSON.parse(localStorage.getItem(key) || '[]');
            list = list.filter(t => t !== type);
            localStorage.setItem(key, JSON.stringify(list));
            resolve({ success: true, message: '已取消打卡' });
        }, 200));
    },

    async getCheckins(username, date) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._get(`${CONFIG.backendBase}/checkin/${username}/${date}`);
        }
        return new Promise(resolve => setTimeout(() => {
            const key = `da_checkin_${username}_${date}`;
            resolve({ success: true, data: JSON.parse(localStorage.getItem(key) || '[]') });
        }, 200));
    },

    async getCheckinStats(username) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._get(`${CONFIG.backendBase}/checkin/stats/${username}`);
        }
        return new Promise(resolve => setTimeout(() => {
            let totalDays = 0, totalCheckins = 0;
            for (let i = 0; i < localStorage.length; i++) {
                const key = localStorage.key(i);
                if (key && key.startsWith(`da_checkin_${username}_`)) {
                    totalDays++;
                    totalCheckins += JSON.parse(localStorage.getItem(key) || '[]').length;
                }
            }
            resolve({ success: true, data: { totalDays, totalCheckins } });
        }, 300));
    },

    async getCheckinHistory(username, days = 7) {
        if (CONFIG.mode === 'backend' || CONFIG.mode === 'dify') {
            return this._get(`${CONFIG.backendBase}/checkin/history/${username}?days=${days}`);
        }
        return new Promise(resolve => setTimeout(() => {
            const result = {};
            const today = new Date();
            for (let i = 0; i < days; i++) {
                const d = new Date(today);
                d.setDate(d.getDate() - i);
                const dateStr = d.toISOString().split('T')[0];
                const key = `da_checkin_${username}_${dateStr}`;
                const list = JSON.parse(localStorage.getItem(key) || '[]');
                if (list.length > 0) result[dateStr] = list;
            }
            resolve({ success: true, data: result });
        }, 300));
    },

    // ========== AI对话 ==========
    async chatWithAI(message, conversationId) {
        const username = DataStore.getCurrentUser() || 'guest';
        if (CONFIG.mode === 'backend') {
            return this._post(`${CONFIG.backendBase}/chat`, { username, message, chatType: 'ai' });
        }
        if (CONFIG.mode === 'dify') {
            const result = await this.callChatApp(CONFIG.apiKeys.aiAssistant, message, conversationId, {});
            if (result.success) return result;
        }
        // mock
        return new Promise(resolve => setTimeout(() => {
            const responses = [
                '根据您的描述，建议您注意以下几点：1. 控制饮食，减少高糖食物摄入；2. 规律运动，每天至少30分钟；3. 定期监测血糖。如果症状持续，请及时就医。',
                '糖尿病患者的饮食应注意：主食选择全谷物，多吃蔬菜，适量优质蛋白，控制总热量。建议少食多餐，避免暴饮暴食。',
                '适合糖尿病患者的运动包括：快走、慢跑、游泳、骑自行车等有氧运动。建议每周至少150分钟，每次30分钟以上，运动强度以微微出汗为宜。',
                '血糖监测的时间点包括：空腹、餐后2小时、睡前。血糖控制不佳时每天监测4-7次，控制良好时每周监测2-4次。',
                '糖尿病常见的并发症包括：糖尿病肾病、糖尿病视网膜病变、糖尿病神经病变、心血管疾病等。定期筛查和良好的血糖控制可以有效预防并发症。',
                '感谢您的咨询！作为AI健康助手，我可以为您提供糖尿病相关的健康建议。但请注意，我的建议不能替代专业医生的诊断和治疗。如有不适，请及时就医。'
            ];
            resolve({ success: true, data: { answer: responses[Math.floor(Math.random() * responses.length)], conversationId: conversationId || 'conv_' + Date.now() } });
        }, 1000));
    },

    async chatWithDoctor(message, doctorId) {
        const username = DataStore.getCurrentUser() || 'guest';
        if (CONFIG.mode === 'backend') {
            // 优先用后端返回的医生列表（main.js 里存的 window.serverDoctors）
            const srv = (typeof window !== 'undefined' && window.serverDoctors) ? window.serverDoctors : [];
            let doctor = srv.find(d => d.id == doctorId) || MockData.doctors.find(d => d.id == doctorId) || srv[0] || MockData.doctors[0];
            return this._post(`${CONFIG.backendBase}/chat`, { username, message, chatType: 'doctor', doctorName: doctor.name });
        }
        if (CONFIG.mode === 'dify') {
            const result = await this.callChatApp(CONFIG.apiKeys.doctorConsult, message, '', { doctor_id: doctorId });
            if (result.success) return { success: true, data: { answer: result.data.answer, doctorId } };
        }
        return new Promise(resolve => setTimeout(() => {
            const doctor = MockData.doctors.find(d => d.id == doctorId) || MockData.doctors[0];
            resolve({ success: true, data: { answer: `您好，我是${doctor.name}医生。${message.includes('血糖') ? '关于血糖问题，建议您定期监测，保持在目标范围内。' : message.includes('饮食') ? '饮食方面建议控制总热量，均衡营养，定时定量进餐。' : '关于您的问题，建议您注意生活方式的调整，定期复查。如有需要，请预约线下就诊。'}`, doctorId: doctor.id } });
        }, 1200));
    },

    async getChatHistory(username, chatType = 'ai') {
        if (CONFIG.mode === 'backend') {
            return this._get(`${CONFIG.backendBase}/chat/history/${username}?type=${chatType}`);
        }
        return new Promise(resolve => setTimeout(() => {
            const key = `da_chat_${username}_${chatType}`;
            resolve({ success: true, data: JSON.parse(localStorage.getItem(key) || '[]') });
        }, 200));
    },

    async clearChatHistory(username, chatType = 'ai') {
        if (CONFIG.mode === 'backend') {
            return this._post(`${CONFIG.backendBase}/chat/clear`, { username, chatType });
        }
        return new Promise(resolve => setTimeout(() => {
            localStorage.removeItem(`da_chat_${username}_${chatType}`);
            resolve({ success: true, message: '已清空' });
        }, 200));
    }
};
