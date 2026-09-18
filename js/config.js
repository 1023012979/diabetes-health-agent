/**
 * 项目配置
 * 三种运行模式：
 * 1. mock    - 纯前端模拟数据（无需后端，开箱即用）
 * 2. backend - 本地 Flask 后端（需要启动 python app.py）
 * 3. dify    - 直接调用 Dify API（需要 Dify 服务）
 */
const CONFIG = {
    // ===== 运行模式：mock / backend / dify =====
    // mock: 纯前端模拟数据，无需后端
    // backend: 本地 Flask 后端 + Ollama/DeepSeek 大模型
    // dify: 直接调用 Dify API
    mode: 'backend',

    // ===== 本地 Flask 后端配置（mode=backend 时使用）=====
    // 开发环境：http://localhost:5000/api
    // 生产环境：修改为你的服务器地址，如 https://your-domain.com/api
    backendBase: 'http://localhost:5000/api',

    // ===== Dify API 配置（mode=dify 时使用）=====
    // 云端版：https://api.dify.ai/v1
    // 私有部署：http://your-dify-server/v1
    difyApiBase: 'https://api.dify.ai/v1',
    apiKeys: {
        aiAssistant: 'app-xxxxxxxxxxxxxxxxxxxxxxxx',
        riskAssessment: 'app-xxxxxxxxxxxxxxxxxxxxxxxx',
        planGenerator: 'app-xxxxxxxxxxxxxxxxxxxxxxxx',
        doctorConsult: 'app-xxxxxxxxxxxxxxxxxxxxxxxx'
    },

    // 请求超时时间（毫秒）
    timeout: 30000,

    // 应用版本
    version: '1.0.0',

    // 是否启用调试模式
    debug: false
};
