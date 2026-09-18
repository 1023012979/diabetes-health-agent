# 糖尿病预治智能助手

基于 DeepSeek + Dify 智能体开发技术的糖尿病预治管理平台前端实现。

## 项目简介

"糖尿病预治智能助手"创新性地融合了 DeepSeek 和 Dify 的前沿智能体开发技术，构建了一个一站式的糖尿病预治管理体系。通过深度对接专业医学知识库，并运用 DeepSeek 大模型，能够对用户输入的健康数据进行全方位、深层次的分析，进而精准预测糖尿病风险。

## 功能模块

- **首页**：轮播图展示、专业医师团队、健康科普文章、糖尿病类型介绍
- **方案定制**：基于用户健康数据生成个性化饮食方案和运动方案
- **生活打卡**：每日健康打卡、打卡记录、打卡数据分析
- **AI助手**：智能健康咨询、糖尿病相关问题解答
- **个人中心**：个人信息管理、健康评估、我的方案、打卡记录
- **健康评估**：基于中国糖尿病风险评分表的糖尿病风险预测
- **医师咨询**：在线与专业医师进行咨询对话
- **登录注册**：用户注册、登录、退出功能

## 技术栈

- **前端**：HTML5 + CSS3 + JavaScript (ES6+)
- **UI框架**：Tailwind CSS
- **图标库**：Font Awesome
- **轮播组件**：Swiper.js
- **后端**：Dify + DeepSeek 大模型（本项目使用模拟数据，可独立运行）
- **数据存储**：localStorage（本地存储）

## 项目结构

```
diabetes-assistant/
├── index.html              # 主入口（底部导航+iframe）
├── login.html              # 登录注册页面
├── README.md               # 项目说明
├── css/
│   ├── index.css           # 主入口样式
│   ├── login.css           # 登录页样式
│   └── style.css           # 通用样式
├── js/
│   ├── index.js            # 主入口脚本（导航切换、工具函数）
│   ├── api.js              # API接口封装
│   ├── login.js            # 登录注册脚本
│   └── mock-data.js        # 模拟数据
├── main/                   # 首页模块
│   ├── main.html
│   ├── article.html        # 文章详情
│   ├── diabetes.html       # 糖尿病类型详情
│   ├── css/
│   └── js/
├── scheme/                 # 方案定制模块
│   ├── scheme.html
│   ├── css/
│   └── js/
├── lifeadvice/             # 生活打卡模块
│   ├── lifeadvice.html
│   ├── css/
│   └── js/
├── ai/                     # AI助手模块
│   ├── aiStart.html
│   ├── css/
│   └── js/
├── mine/                   # 个人中心模块
│   ├── mine.html
│   ├── css/
│   └── js/
├── userinfo/               # 个人信息/健康评估模块
│   ├── userinfo.html       # 个人信息展示
│   ├── diabetesinfo.html   # 糖尿病情况选择
│   ├── healthinfo.html     # 健康信息填写
│   ├── assessment.html     # 风险评估结果
│   ├── css/
│   └── js/
└── img/                    # 图片资源
```

## 快速开始

### 方式一：直接打开（推荐）

1. 下载项目到本地
2. 双击 `index.html` 文件，在浏览器中打开即可使用

### 方式二：使用本地服务器

```bash
# 进入项目目录
cd diabetes-assistant

# 使用 Python 启动本地服务器
python -m http.server 8000

# 或使用 Node.js
npx serve .

# 浏览器访问
# http://localhost:8000
```

## 演示账号

- **普通用户**：user / user123
- **管理员**：admin / admin123

## 核心功能说明

### 糖尿病风险评估

基于《中国2型糖尿病防治指南（2020年版）》中的中国糖尿病风险评分表，包含以下评分指标：

- 年龄（20-74岁）
- 体质指数（BMI）
- 腰围
- 收缩压
- 糖尿病家族史
- 性别

评分范围 0-51 分，≥25 分为高风险人群。

### 个性化方案定制

根据用户健康数据，AI 生成：
- 每日饮食方案（三餐+加餐，含热量估算）
- 每周运动方案（有氧运动+力量训练）
- 健康小贴士

### 生活打卡

支持 6 项健康打卡：
- 饮食控制
- 运动锻炼
- 按时服药
- 血糖监测
- 规律作息
- 足量饮水

提供打卡记录查询和数据分析功能。

## 与 Dify 后端对接

本项目**已内置真实 Dify API 调用支持**，无需修改代码，只需修改配置即可切换。

### 第一步：在 Dify 平台创建应用

需要创建以下4个应用（在 Dify 中创建后获取各自的 API Key）：

| 应用类型 | 用途 | 对应配置项 |
|---------|------|-----------|
| 对话型应用 | AI健康助手 | `apiKeys.aiAssistant` |
| 工作流应用 | 糖尿病风险评估 | `apiKeys.riskAssessment` |
| 工作流应用 | 个性化方案生成 | `apiKeys.planGenerator` |
| 对话型应用 | 医师咨询 | `apiKeys.doctorConsult` |

### 第二步：修改配置文件

打开 `js/config.js`，修改以下内容：

```javascript
const CONFIG = {
    // 改为 false 启用真实 Dify API
    useMock: false,

    // 你的 Dify API 地址
    // 云端版：https://api.dify.ai/v1
    // 私有部署：http://你的服务器地址/v1
    difyApiBase: 'https://api.dify.ai/v1',

    // 填入你在 Dify 中获取的 API Key
    apiKeys: {
        aiAssistant: 'app-你的AI助手Key',
        riskAssessment: 'app-你的风险评估工作流Key',
        planGenerator: 'app-你的方案生成工作流Key',
        doctorConsult: 'app-你的医师咨询Key'
    }
};
```

### 第三步：Dify 工作流输入变量约定

**风险评估工作流**输入变量：
- `age`（年龄）
- `gender`（性别：male/female）
- `height`（身高 cm）
- `weight`（体重 kg）
- `waistline`（腰围 cm）
- `systolic_pressure`（收缩压 mmHg）
- `family_history`（家族史：yes/no）

输出变量：`score`、`risk_level`、`risk_desc`、`advice`、`bmi`

**方案生成工作流**输入变量：
- `age`、`gender`、`height`、`weight`
- `has_diabetes`（是否患病：yes/no）
- `diabetes_type`（糖尿病类型）

输出变量：`diet`（数组）、`exercise`（数组）、`tips`（数组）

### 降级机制

当真实 API 调用失败时（网络错误、Key无效等），系统会自动降级到本地模拟数据，并提示"服务暂不可用，使用默认方案"，保证用户体验不中断。

### 注意：跨域问题（CORS）

如果你的 Dify 是私有部署，需要在 Dify 服务端配置允许跨域（CORS），否则浏览器会拦截请求。云端版 Dify（api.dify.ai）已默认支持跨域。

## 开发环境

- **操作系统**：Windows 10/11
- **开发工具**：Visual Studio Code
- **浏览器**：Chrome / Edge（推荐）
- **AI辅助工具**：Cline 插件 + DeepSeek 大模型

## 注意事项

1. 本项目为教学实训项目，医疗相关内容仅供参考，不能替代专业医生诊断
2. 所有用户数据存储在浏览器本地（localStorage），清除浏览器数据会丢失
3. 建议使用现代浏览器（Chrome 90+、Edge 90+、Firefox 88+）访问
4. 图片资源使用在线占位图，实际项目中可替换为真实图片

## 许可证

本项目仅用于教学实训目的。
