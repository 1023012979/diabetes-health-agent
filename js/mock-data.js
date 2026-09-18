/**
 * 糖尿病预治智能助手 - 模拟数据
 * 所有数据存储在localStorage中，模拟后端Dify API
 */

const MockData = {
    // 医生数据
    doctors: [
        { id: 1, name: '张明远', title: '主任医师', dept: '内分泌科主任', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=doctor1', desc: '从事内分泌临床工作20余年，擅长糖尿病及并发症的诊治。' },
        { id: 2, name: '李静怡', title: '专科医师', dept: '糖尿病专科', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=doctor2', desc: '专注于2型糖尿病的个体化治疗，擅长胰岛素方案制定。' },
        { id: 3, name: '王建国', title: '营养科专家', dept: '营养科专家', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=doctor3', desc: '临床营养学专家，擅长糖尿病饮食指导和营养干预。' }
    ],

    // 健康科普文章
    articles: [
        { id: 1, title: '糖尿病患者的饮食指南', desc: '了解哪些食物适合糖尿病患者，如何合理安排三餐，控制血糖水平...', cover: 'https://picsum.photos/seed/a1/400/300', views: 1200, author: '医学研究员', date: '2024-01-15', content: '糖尿病饮食是糖尿病治疗的重要组成部分。合理的饮食控制可以帮助患者稳定血糖、减轻体重、预防并发症。\n\n一、饮食原则\n1. 控制总热量：根据患者的年龄、性别、体重、活动量计算每日所需总热量。\n2. 均衡营养：碳水化合物占50-60%，蛋白质占15-20%，脂肪占25-30%。\n3. 定时定量：规律进餐，避免暴饮暴食。\n\n二、推荐食物\n- 全谷物：燕麦、糙米、全麦面包\n- 蔬菜：绿叶蔬菜、西兰花、黄瓜\n- 优质蛋白：鱼、禽、蛋、豆制品\n- 健康脂肪：橄榄油、坚果\n\n三、需限制的食物\n- 精制糖：糖果、蛋糕、饮料\n- 高盐食物：腌制品、加工肉类\n- 高脂食物：油炸食品、动物内脏' },
        { id: 2, title: '适合糖尿病患者的运动建议', desc: '掌握正确的运动方式和强度，帮助控制血糖，提高生活质量...', cover: 'https://picsum.photos/seed/a2/400/300', views: 856, author: '康复治疗师', date: '2024-01-12', content: '运动疗法是糖尿病综合治疗的重要组成部分。规律运动可以提高胰岛素敏感性、降低血糖、控制体重、改善心肺功能。\n\n一、运动类型\n1. 有氧运动：快走、慢跑、游泳、骑自行车\n2. 抗阻运动：哑铃、弹力带、自重训练\n3. 柔韧性运动：瑜伽、拉伸\n\n二、运动强度\n- 中等强度：运动时心率达到最大心率的60-70%\n- 简单判断：运动时能说话但不能唱歌\n\n三、运动时间\n- 每周至少150分钟中等强度有氧运动\n- 每次运动30-45分钟\n- 餐后1-2小时运动最佳\n\n四、注意事项\n1. 运动前监测血糖，低于5.6mmol/L需先加餐\n2. 随身携带糖果，预防低血糖\n3. 选择合适的鞋袜，保护足部\n4. 运动后监测血糖，了解运动效果' },
        { id: 3, title: '如何正确监测血糖水平', desc: '学习血糖监测的正确方法，了解不同时间点监测的意义和注意事项...', cover: 'https://picsum.photos/seed/a3/400/300', views: 1500, author: '糖尿病教育护士', date: '2024-01-10', content: '血糖监测是糖尿病管理的重要环节，正确的血糖监测可以帮助患者了解血糖控制情况，指导治疗方案调整。\n\n一、监测时间点\n1. 空腹血糖：禁食8-12小时后，早餐前采血\n2. 餐后2小时血糖：从吃第一口饭开始计时，2小时后采血\n3. 睡前血糖：晚上睡觉前采血\n4. 随机血糖：任意时间采血\n\n二、监测频率\n- 血糖控制不佳：每天监测4-7次\n- 血糖控制良好：每周监测2-4次\n- 使用胰岛素：根据治疗方案确定监测频率\n\n三、正常参考值\n- 空腹血糖：3.9-6.1mmol/L\n- 餐后2小时血糖：<7.8mmol/L\n- 糖尿病患者控制目标：空腹4.4-7.0mmol/L，餐后<10.0mmol/L\n\n四、注意事项\n1. 采血前用温水洗手，酒精消毒待干\n2. 采血部位选择手指侧面，减轻疼痛\n3. 定期校准血糖仪\n4. 记录血糖值，便于医生调整治疗方案' }
    ],

    // 糖尿病类型
    diabetesTypes: [
        { id: 1, name: '1型糖尿病', cover: 'https://picsum.photos/seed/t1/400/300', desc: '胰岛素依赖型，多发于青少年，需终身注射胰岛素治疗...', mechanism: '1型糖尿病是由于胰岛β细胞被破坏，导致胰岛素绝对缺乏而引起的糖尿病。其发病与遗传因素、环境因素（如病毒感染）和自身免疫有关。', clinical: '1. 起病急骤，多在20岁以前发病\n2. 典型"三多一少"症状：多饮、多食、多尿、体重减轻\n3. 易发生酮症酸中毒\n4. 空腹及餐后胰岛素水平低下', treatment: '1. 胰岛素替代治疗：需终身使用胰岛素\n2. 胰岛素方案：基础+餐时胰岛素方案\n3. 血糖监测：每天至少4次\n4. 饮食控制和运动疗法' },
        { id: 2, name: '2型糖尿病', cover: 'https://picsum.photos/seed/t2/400/300', desc: '非胰岛素依赖型，与生活方式相关，可通过饮食运动控制...', mechanism: '2型糖尿病是由于胰岛素抵抗和胰岛β细胞功能减退导致的糖尿病。其发病与遗传因素、肥胖、久坐生活方式、高热量饮食等密切相关。', clinical: '1. 起病隐匿，多在40岁以后发病\n2. 早期可无明显症状，常在体检时发现\n3. 常伴有肥胖、高血压、血脂异常\n4. 不易发生酮症酸中毒', treatment: '1. 生活方式干预：饮食控制、运动、减重\n2. 口服降糖药：二甲双胍、磺脲类、DPP-4抑制剂等\n3. 胰岛素治疗：口服药控制不佳时使用\n4. 血糖监测和并发症筛查' },
        { id: 3, name: '妊娠糖尿病', cover: 'https://picsum.photos/seed/t3/400/300', desc: '孕期特有的糖代谢异常，需严格控制血糖保障母婴健康...', mechanism: '妊娠糖尿病是指在妊娠期间首次发生或发现的糖代谢异常。其发病与妊娠期胎盘分泌的激素（如胎盘生乳素、雌激素、孕激素）导致胰岛素抵抗有关。', clinical: '1. 多发生在妊娠中晚期\n2. 常无明显症状，通过口服葡萄糖耐量试验（OGTT）诊断\n3. 增加巨大儿、新生儿低血糖、剖宫产风险\n4. 产后多数恢复正常，但未来患2型糖尿病风险增加', treatment: '1. 饮食控制：保证营养均衡，控制总热量\n2. 适当运动：散步、孕妇瑜伽\n3. 血糖监测：每天监测空腹及餐后血糖\n4. 胰岛素治疗：饮食运动控制不佳时使用' },
        { id: 4, name: '特殊糖尿病', cover: 'https://picsum.photos/seed/t4/400/300', desc: '由遗传疾病等特殊情况引起的糖尿病，了解预防和治疗方法...', mechanism: '特殊类型糖尿病包括胰岛β细胞功能基因缺陷、胰岛素作用基因缺陷、胰腺外分泌疾病、内分泌疾病、药物或化学品所致糖尿病等。', clinical: '1. 有明确的病因或基础疾病\n2. 临床表现因病因不同而异\n3. 部分类型有家族遗传倾向\n4. 诊断需要特殊检查', treatment: '1. 病因治疗：针对原发病进行治疗\n2. 血糖控制：根据病情选择口服药或胰岛素\n3. 遗传咨询：对遗传性糖尿病进行遗传咨询\n4. 定期随访和并发症筛查' }
    ],

    // 轮播图
    banners: [
        { id: 1, image: 'https://picsum.photos/seed/banner1/800/400', title: '科学控糖，健康生活' },
        { id: 2, image: 'https://picsum.photos/seed/banner2/800/400', title: 'AI智能助手，守护您的健康' },
        { id: 3, image: 'https://picsum.photos/seed/banner3/800/400', title: '专业医师团队，在线为您服务' }
    ],

    // 生活方案模板
    lifePlans: {
        diet: [
            { time: '早餐', content: '全麦面包2片 + 鸡蛋1个 + 牛奶250ml + 凉拌黄瓜', calories: '约400千卡' },
            { time: '上午加餐', content: '苹果1个（中等大小）', calories: '约90千卡' },
            { time: '午餐', content: '糙米饭1碗（约100g）+ 清蒸鱼100g + 炒时蔬200g', calories: '约550千卡' },
            { time: '下午加餐', content: '无糖酸奶150g + 坚果10g', calories: '约150千卡' },
            { time: '晚餐', content: '杂粮粥1碗 + 鸡胸肉80g + 蒜蓉西兰花200g', calories: '约450千卡' }
        ],
        exercise: [
            { day: '周一', content: '快走30分钟 + 上肢力量训练15分钟', intensity: '中等强度' },
            { day: '周二', content: '游泳30分钟', intensity: '中等强度' },
            { day: '周三', content: '快走30分钟 + 下肢力量训练15分钟', intensity: '中等强度' },
            { day: '周四', content: '骑自行车40分钟', intensity: '中等强度' },
            { day: '周五', content: '快走30分钟 + 核心训练15分钟', intensity: '中等强度' },
            { day: '周六', content: '户外徒步1小时', intensity: '中低强度' },
            { day: '周日', content: '休息或轻度拉伸20分钟', intensity: '低强度' }
        ]
    },

    // 打卡项目
    checkinItems: [
        { id: 'diet', name: '饮食控制', icon: 'utensils', desc: '按饮食方案进餐' },
        { id: 'exercise', name: '运动锻炼', icon: 'running', desc: '完成今日运动计划' },
        { id: 'medicine', name: '按时服药', icon: 'pills', desc: '按时服用降糖药物' },
        { id: 'monitor', name: '血糖监测', icon: 'tint', desc: '监测并记录血糖值' },
        { id: 'sleep', name: '规律作息', icon: 'moon', desc: '保证充足睡眠' },
        { id: 'water', name: '足量饮水', icon: 'glass-water', desc: '每日饮水1500-2000ml' }
    ]
};

/**
 * 数据存储管理
 */
const DataStore = {
    // 初始化数据
    init() {
        if (!localStorage.getItem('da_initialized')) {
            localStorage.setItem('da_users', JSON.stringify([
                { username: 'admin', password: 'admin123', role: 'admin' },
                { username: 'user', password: 'user123', role: 'user' }
            ]));
            localStorage.setItem('da_current_user', '');
            localStorage.setItem('da_user_profiles', JSON.stringify({}));
            localStorage.setItem('da_checkins', JSON.stringify({}));
            localStorage.setItem('da_initialized', 'true');
        }
    },

    // 用户相关
    register(username, password) {
        const users = JSON.parse(localStorage.getItem('da_users') || '[]');
        if (users.find(u => u.username === username)) {
            return { success: false, message: '用户名已存在' };
        }
        users.push({ username, password, role: 'user' });
        localStorage.setItem('da_users', JSON.stringify(users));
        return { success: true, message: '注册成功' };
    },

    login(username, password) {
        const users = JSON.parse(localStorage.getItem('da_users') || '[]');
        const user = users.find(u => u.username === username && u.password === password);
        if (user) {
            localStorage.setItem('da_current_user', username);
            return { success: true, user };
        }
        return { success: false, message: '用户名或密码错误' };
    },

    logout() {
        localStorage.setItem('da_current_user', '');
    },

    getCurrentUser() {
        return localStorage.getItem('da_current_user') || '';
    },

    // 用户健康档案
    getUserProfile(username) {
        const profiles = JSON.parse(localStorage.getItem('da_user_profiles') || '{}');
        return profiles[username] || null;
    },

    saveUserProfile(username, profile) {
        const profiles = JSON.parse(localStorage.getItem('da_user_profiles') || '{}');
        profiles[username] = profile;
        localStorage.setItem('da_user_profiles', JSON.stringify(profiles));
    },

    // 打卡相关
    getCheckins(username, date) {
        const checkins = JSON.parse(localStorage.getItem('da_checkins') || '{}');
        const userCheckins = checkins[username] || {};
        return userCheckins[date] || [];
    },

    saveCheckin(username, date, itemId) {
        const checkins = JSON.parse(localStorage.getItem('da_checkins') || '{}');
        if (!checkins[username]) checkins[username] = {};
        if (!checkins[username][date]) checkins[username][date] = [];
        if (!checkins[username][date].includes(itemId)) {
            checkins[username][date].push(itemId);
        }
        localStorage.setItem('da_checkins', JSON.stringify(checkins));
    },

    cancelCheckin(username, date, itemId) {
        const checkins = JSON.parse(localStorage.getItem('da_checkins') || '{}');
        if (checkins[username] && checkins[username][date]) {
            checkins[username][date] = checkins[username][date].filter(id => id !== itemId);
            localStorage.setItem('da_checkins', JSON.stringify(checkins));
        }
    },

    getCheckinStats(username) {
        const checkins = JSON.parse(localStorage.getItem('da_checkins') || '{}');
        const userCheckins = checkins[username] || {};
        const dates = Object.keys(userCheckins).sort();
        const stats = {
            totalDays: dates.length,
            totalCheckins: 0,
            weeklyData: [],
            recentDays: []
        };
        dates.forEach(date => {
            stats.totalCheckins += userCheckins[date].length;
        });
        // 最近7天数据
        const today = new Date();
        for (let i = 6; i >= 0; i--) {
            const d = new Date(today);
            d.setDate(d.getDate() - i);
            const dateStr = d.toISOString().split('T')[0];
            const count = userCheckins[dateStr] ? userCheckins[dateStr].length : 0;
            stats.weeklyData.push({ date: dateStr, count });
        }
        return stats;
    }
};

// 初始化
DataStore.init();
