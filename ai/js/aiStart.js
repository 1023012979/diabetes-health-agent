/**
 * AI助手页脚本
 * 支持 mock / backend 两种模式
 */
let conversationId = '';
let messageCount = 0;

window.onload = function () {
    loadChatHistory();
};

// 发送快捷问题
function sendQuickQuestion(question) {
    document.getElementById('chatInput').value = question;
    sendMessage();
}

// 发送消息
async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    if (!message) return;

    if (messageCount === 0) {
        document.getElementById('welcomeMessage').classList.add('hidden');
    }

    addMessage(message, 'user');
    input.value = '';
    messageCount++;

    document.getElementById('loadingIndicator').classList.remove('hidden');
    scrollToBottom();

    const res = await API.chatWithAI(message, conversationId);
    document.getElementById('loadingIndicator').classList.add('hidden');
    if (res.success) {
        conversationId = res.data.conversationId;
        addMessage(res.data.answer, 'ai');
    }
    scrollToBottom();
}

// 添加消息
function addMessage(content, type) {
    const container = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');

    if (type === 'user') {
        messageDiv.className = 'flex justify-end';
        messageDiv.innerHTML = `
            <div class="bg-blue-600 text-white rounded-2xl rounded-tr-sm p-3 max-w-[80%] shadow-sm">
                <p class="text-sm leading-relaxed">${content}</p>
            </div>
        `;
    } else {
        messageDiv.className = 'flex justify-start';
        messageDiv.innerHTML = `
            <div class="flex items-start">
                <div class="w-8 h-8 bg-gradient-to-br from-purple-500 to-blue-500 rounded-full flex items-center justify-center mr-2 flex-shrink-0">
                    <i class="fas fa-robot text-white text-xs"></i>
                </div>
                <div class="bg-white rounded-2xl rounded-tl-sm p-3 max-w-[80%] shadow-sm">
                    <p class="text-sm text-gray-700 leading-relaxed">${content}</p>
                </div>
            </div>
        `;
    }
    container.appendChild(messageDiv);
}

// 滚动到底部
function scrollToBottom() {
    setTimeout(() => {
        window.scrollTo(0, document.body.scrollHeight);
    }, 100);
}

// 清空对话
async function clearChat() {
    if (!confirm('确定要清空对话记录吗？')) return;
    const username = DataStore.getCurrentUser();
    if (username) {
        await API.clearChatHistory(username, 'ai');
    }
    document.getElementById('chatMessages').innerHTML = '';
    document.getElementById('welcomeMessage').classList.remove('hidden');
    conversationId = '';
    messageCount = 0;
    localStorage.removeItem('da_chat_history');
    Utils.showToast('对话已清空');
}

// 加载对话历史
async function loadChatHistory() {
    const username = DataStore.getCurrentUser();
    if (!username) return;

    if (CONFIG.mode === 'backend') {
        const result = await API.getChatHistory(username, 'ai');
        if (result.success && result.data && result.data.length > 0) {
            document.getElementById('welcomeMessage').classList.add('hidden');
            messageCount = result.data.length;
            result.data.forEach(msg => {
                addMessage(msg.content, msg.role === 'user' ? 'user' : 'ai');
            });
        }
    } else {
        // mock模式用localStorage
        const history = localStorage.getItem('da_chat_history');
        if (history) {
            const messages = JSON.parse(history);
            if (messages.length > 0) {
                document.getElementById('welcomeMessage').classList.add('hidden');
                messageCount = messages.length;
                messages.forEach(msg => addMessage(msg.content, msg.type));
            }
        }
    }
}

// 回车发送
document.addEventListener('keypress', function(e) {
    if (e.key === 'Enter' && document.activeElement.id === 'chatInput') {
        sendMessage();
    }
});
