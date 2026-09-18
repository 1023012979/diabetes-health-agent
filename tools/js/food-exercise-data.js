/**
 * 食物和运动数据库
 * 用于饮食热量查询和运动消耗计算
 */

// ========== 食物数据库（每100g的营养成分） ==========
const FOOD_DATABASE = [
    // 主食类
    { name: '米饭（蒸）', category: '主食', calories: 116, protein: 2.6, fat: 0.3, carbs: 25.9 },
    { name: '馒头', category: '主食', calories: 223, protein: 7.0, fat: 1.1, carbs: 47.0 },
    { name: '面条（煮）', category: '主食', calories: 109, protein: 2.7, fat: 0.2, carbs: 24.3 },
    { name: '全麦面包', category: '主食', calories: 246, protein: 8.5, fat: 3.2, carbs: 44.0 },
    { name: '燕麦片', category: '主食', calories: 367, protein: 15.0, fat: 6.7, carbs: 61.6 },
    { name: '玉米（鲜）', category: '主食', calories: 112, protein: 4.0, fat: 1.2, carbs: 22.8 },
    { name: '红薯', category: '主食', calories: 99, protein: 1.1, fat: 0.2, carbs: 24.7 },
    { name: '土豆', category: '主食', calories: 76, protein: 2.0, fat: 0.2, carbs: 17.2 },
    { name: '小米粥', category: '主食', calories: 46, protein: 1.4, fat: 0.7, carbs: 8.4 },
    { name: '包子（猪肉馅）', category: '主食', calories: 227, protein: 9.0, fat: 9.5, carbs: 27.0 },

    // 蔬菜类
    { name: '白菜', category: '蔬菜', calories: 17, protein: 1.5, fat: 0.1, carbs: 3.2 },
    { name: '菠菜', category: '蔬菜', calories: 24, protein: 2.6, fat: 0.3, carbs: 4.5 },
    { name: '西兰花', category: '蔬菜', calories: 33, protein: 4.1, fat: 0.6, carbs: 4.3 },
    { name: '黄瓜', category: '蔬菜', calories: 15, protein: 0.8, fat: 0.2, carbs: 2.9 },
    { name: '西红柿', category: '蔬菜', calories: 19, protein: 0.9, fat: 0.2, carbs: 4.0 },
    { name: '芹菜', category: '蔬菜', calories: 14, protein: 0.8, fat: 0.1, carbs: 3.0 },
    { name: '胡萝卜', category: '蔬菜', calories: 37, protein: 1.0, fat: 0.2, carbs: 8.8 },
    { name: '茄子', category: '蔬菜', calories: 21, protein: 1.1, fat: 0.2, carbs: 4.9 },
    { name: '青椒', category: '蔬菜', calories: 22, protein: 1.0, fat: 0.2, carbs: 5.4 },
    { name: '冬瓜', category: '蔬菜', calories: 11, protein: 0.4, fat: 0.2, carbs: 2.6 },
    { name: '南瓜', category: '蔬菜', calories: 22, protein: 0.7, fat: 0.1, carbs: 5.3 },
    { name: '豆芽', category: '蔬菜', calories: 16, protein: 2.1, fat: 0.1, carbs: 2.9 },

    // 水果类
    { name: '苹果', category: '水果', calories: 53, protein: 0.2, fat: 0.2, carbs: 13.5 },
    { name: '香蕉', category: '水果', calories: 91, protein: 1.4, fat: 0.2, carbs: 22.0 },
    { name: '橙子', category: '水果', calories: 47, protein: 0.8, fat: 0.2, carbs: 11.1 },
    { name: '梨', category: '水果', calories: 44, protein: 0.4, fat: 0.2, carbs: 11.0 },
    { name: '葡萄', category: '水果', calories: 44, protein: 0.5, fat: 0.2, carbs: 10.3 },
    { name: '西瓜', category: '水果', calories: 25, protein: 0.6, fat: 0.1, carbs: 5.8 },
    { name: '草莓', category: '水果', calories: 30, protein: 1.0, fat: 0.2, carbs: 7.1 },
    { name: '猕猴桃', category: '水果', calories: 56, protein: 0.8, fat: 0.6, carbs: 14.5 },
    { name: '柚子', category: '水果', calories: 41, protein: 0.8, fat: 0.2, carbs: 9.5 },
    { name: '火龙果', category: '水果', calories: 51, protein: 1.1, fat: 0.2, carbs: 13.3 },

    // 肉蛋类
    { name: '鸡胸肉', category: '肉蛋', calories: 133, protein: 19.4, fat: 5.0, carbs: 2.5 },
    { name: '鸡腿肉', category: '肉蛋', calories: 181, protein: 16.0, fat: 13.0, carbs: 0 },
    { name: '猪瘦肉', category: '肉蛋', calories: 143, protein: 20.3, fat: 6.2, carbs: 1.5 },
    { name: '猪五花肉', category: '肉蛋', calories: 395, protein: 13.6, fat: 37.0, carbs: 2.4 },
    { name: '牛肉（瘦）', category: '肉蛋', calories: 125, protein: 20.2, fat: 4.2, carbs: 1.2 },
    { name: '羊肉（瘦）', category: '肉蛋', calories: 118, protein: 20.5, fat: 3.9, carbs: 0 },
    { name: '鱼肉（草鱼）', category: '肉蛋', calories: 113, protein: 16.6, fat: 5.2, carbs: 0 },
    { name: '虾仁', category: '肉蛋', calories: 48, protein: 10.4, fat: 0.6, carbs: 0.4 },
    { name: '鸡蛋', category: '肉蛋', calories: 144, protein: 13.3, fat: 8.8, carbs: 2.8 },
    { name: '鸭蛋', category: '肉蛋', calories: 180, protein: 12.6, fat: 13.0, carbs: 3.1 },

    // 豆奶制品
    { name: '豆腐', category: '豆奶', calories: 81, protein: 8.1, fat: 3.7, carbs: 4.2 },
    { name: '豆浆', category: '豆奶', calories: 31, protein: 1.8, fat: 0.7, carbs: 1.1 },
    { name: '牛奶', category: '豆奶', calories: 54, protein: 3.0, fat: 3.2, carbs: 3.4 },
    { name: '酸奶', category: '豆奶', calories: 72, protein: 2.5, fat: 2.7, carbs: 9.3 },
    { name: '奶酪', category: '豆奶', calories: 328, protein: 25.7, fat: 23.5, carbs: 3.5 },
    { name: '腐竹', category: '豆奶', calories: 459, protein: 44.6, fat: 21.7, carbs: 22.3 },

    // 坚果类
    { name: '花生', category: '坚果', calories: 574, protein: 24.8, fat: 44.3, carbs: 21.7 },
    { name: '核桃', category: '坚果', calories: 627, protein: 14.9, fat: 58.8, carbs: 19.1 },
    { name: '杏仁', category: '坚果', calories: 578, protein: 22.5, fat: 45.4, carbs: 23.9 },
    { name: '腰果', category: '坚果', calories: 552, protein: 17.3, fat: 36.7, carbs: 41.6 },
    { name: '瓜子', category: '坚果', calories: 606, protein: 22.6, fat: 52.8, carbs: 12.5 },

    // 饮料零食
    { name: '可乐', category: '饮料', calories: 43, protein: 0, fat: 0, carbs: 10.6 },
    { name: '果汁', category: '饮料', calories: 45, protein: 0.5, fat: 0.1, carbs: 10.5 },
    { name: '绿茶（无糖）', category: '饮料', calories: 1, protein: 0, fat: 0, carbs: 0 },
    { name: '咖啡（黑）', category: '饮料', calories: 2, protein: 0.2, fat: 0, carbs: 0 },
    { name: '巧克力', category: '零食', calories: 586, protein: 4.3, fat: 40.1, carbs: 53.4 },
    { name: '薯片', category: '零食', calories: 547, protein: 7.5, fat: 37.0, carbs: 48.0 },
    { name: '饼干', category: '零食', calories: 433, protein: 9.0, fat: 12.7, carbs: 70.6 },
];

// ========== 运动数据库（MET值：每公斤体重每小时消耗的热量倍数） ==========
const EXERCISE_DATABASE = [
    // 有氧运动
    { name: '散步（慢）', category: '有氧', met: 2.5 },
    { name: '快走', category: '有氧', met: 4.3 },
    { name: '慢跑', category: '有氧', met: 7.0 },
    { name: '跑步（8km/h）', category: '有氧', met: 8.3 },
    { name: '跑步（10km/h）', category: '有氧', met: 9.8 },
    { name: '跑步（12km/h）', category: '有氧', met: 11.5 },
    { name: '游泳（慢）', category: '有氧', met: 4.5 },
    { name: '游泳（中速）', category: '有氧', met: 7.0 },
    { name: '游泳（快）', category: '有氧', met: 9.8 },
    { name: '骑自行车（慢）', category: '有氧', met: 4.0 },
    { name: '骑自行车（中速）', category: '有氧', met: 6.8 },
    { name: '骑自行车（快）', category: '有氧', met: 9.5 },
    { name: '跳绳', category: '有氧', met: 10.0 },
    { name: '椭圆机', category: '有氧', met: 5.0 },
    { name: '动感单车', category: '有氧', met: 7.5 },
    { name: '爬楼梯', category: '有氧', met: 8.0 },
    { name: '登山', category: '有氧', met: 6.0 },
    { name: '广场舞', category: '有氧', met: 4.5 },
    { name: '瑜伽', category: '有氧', met: 2.5 },
    { name: '太极拳', category: '有氧', met: 3.0 },

    // 力量训练
    { name: '力量训练（轻）', category: '力量', met: 3.5 },
    { name: '力量训练（中）', category: '力量', met: 5.0 },
    { name: '力量训练（重）', category: '力量', met: 6.0 },
    { name: '哑铃训练', category: '力量', met: 4.5 },
    { name: '俯卧撑/仰卧起坐', category: '力量', met: 3.8 },
    { name: '引体向上', category: '力量', met: 5.5 },

    // 球类运动
    { name: '乒乓球', category: '球类', met: 4.0 },
    { name: '羽毛球', category: '球类', met: 5.5 },
    { name: '网球', category: '球类', met: 6.0 },
    { name: '篮球', category: '球类', met: 6.5 },
    { name: '足球', category: '球类', met: 7.0 },
    { name: '排球', category: '球类', met: 4.0 },
    { name: '高尔夫', category: '球类', met: 3.5 },
    { name: '保龄球', category: '球类', met: 3.0 },

    // 日常活动
    { name: '睡觉', category: '日常', met: 0.9 },
    { name: '坐着（办公）', category: '日常', met: 1.5 },
    { name: '站立', category: '日常', met: 1.8 },
    { name: '做家务', category: '日常', met: 2.5 },
    { name: '做饭', category: '日常', met: 2.2 },
    { name: '打扫卫生', category: '日常', met: 3.0 },
    { name: '擦窗户', category: '日常', met: 3.5 },
    { name: '洗衣服', category: '日常', met: 2.3 },
    { name: '购物（走路）', category: '日常', met: 3.0 },
    { name: '开车', category: '日常', met: 1.5 },
];

// 食物分类列表
const FOOD_CATEGORIES = ['全部', '主食', '蔬菜', '水果', '肉蛋', '豆奶', '坚果', '饮料', '零食'];

// 运动分类列表
const EXERCISE_CATEGORIES = ['全部', '有氧', '力量', '球类', '日常'];
