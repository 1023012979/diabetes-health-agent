/**
 * 项目配置
 * 三种运行模式：
 * 1. mock    - 纯前端模拟数据（无需后端，开箱即用）
 * 2. backend - 本地 Flask 后端（需要启动 python app.py）
 * 3. dify    - 直接调用 Dify API（需要 Dify 服务）
 */
const CONFIG = {
    // ===== 运行模式：mock / backend / dify =====
    // backend: 本地Flask后端 + Ollama本地大模型（推荐，完全免费）
    mode: 'backend',

    // ===== 本地 Flask 后端配置（mode=backend 时使用）=====
    backendBase: 'http://localhost:5000/api',

    // ===== Dify API 配置（mode=dify 时使用）=====
    // 本地部署的Dify地址
    difyApiBase: 'http://localhost/v1',
    apiKeys: {
        aiAssistant: 'app-xxxxxxxxxxxxxxxxxxxxxxxx',
        riskAssessment: 'app-xxxxxxxxxxxxxxxxxxxxxxxx',
        planGenerator: 'app-xxxxxxxxxxxxxxxxxxxxxxxx',
        doctorConsult: 'app-xxxxxxxxxxxxxxxxxxxxxxxx'
    },

    // 请求超时时间（毫秒）
    timeout: 30000
};
