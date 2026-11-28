/**
 * 首页脚本
 */
let currentDoctor = null;
window.serverDoctors = [];

window.onload = function () {
    document.getElementById('doctorModal').style.display = 'none';
    loadHomeData();
    initSwiper();
};

// 加载首页数据
function loadHomeData() {
    API.getHomeData().then(res => {
        if (res.success) {
            window.serverDoctors = res.data.doctors || [];
            renderBanners(res.data.banners);
            renderDoctors(res.data.doctors);
            renderArticles(res.data.articles);
            renderDiabetesTypes(res.data.diabetesTypes);
        }
    });
}

// 初始化轮播图
function initSwiper() {
    setTimeout(() => {
        new Swiper('.mainSwiper', {
            loop: true,
            autoplay: {
                delay: 3000,
                disableOnInteraction: false,
            },
            pagination: {
                el: '.swiper-pagination',
                clickable: true,
            },
        });
    }, 500);
}

// 渲染轮播图
function renderBanners(banners) {
    const wrapper = document.getElementById('bannerWrapper');
    wrapper.innerHTML = banners.map(banner => `
        <div class="swiper-slide">
            <img src="${banner.image}" alt="${banner.title}">
        </div>
    `).join('');
}

// 渲染医生列表
function renderDoctors(doctors) {
    const container = document.getElementById('doctorList');
    container.innerHTML = doctors.map(doctor => `
        <div class="doctor-card" onclick="openDoctorModal(${doctor.id})">
            <div class="flex flex-col items-center">
                <div class="relative mb-2">
                    <img src="${doctor.avatar}" alt="${doctor.name}" class="doctor-avatar">
                    <div class="doctor-badge">${doctor.title}</div>
                </div>
                <h3 class="text-sm font-semibold text-gray-800 text-center mb-1">${doctor.name}</h3>
                <p class="text-xs text-gray-500 text-center mb-2">${doctor.department}</p>
                <button class="text-xs text-blue-600 border border-blue-600 px-3 py-1 rounded-full hover:bg-blue-50 transition">
                    立即咨询
                </button>
            </div>
        </div>
    `).join('');
}

// 渲染文章列表
function renderArticles(articles) {
    const container = document.getElementById('articleList');
    container.innerHTML = articles.map(article => `
        <div class="article-item" onclick="openArticle(${article.id})">
            <div class="flex">
                <div class="flex-shrink-0 mr-3">
                    <img src="${article.cover}" alt="${article.title}" class="article-cover">
                </div>
                <div class="flex-1 min-w-0">
                    <h3 class="text-sm font-semibold text-gray-800 mb-1 line-clamp-1">${article.title}</h3>
                    <p class="text-xs text-gray-500 mb-2 line-clamp-2">${article.summary}</p>
                    <div class="flex items-center text-xs text-gray-400">
                        <i class="fas fa-eye mr-1"></i>
                        <span>${article.views || 1280} 浏览</span>
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

// 渲染糖尿病类型
function renderDiabetesTypes(types) {
    const container = document.getElementById('typeList');
    container.innerHTML = types.map(type => `
        <div class="category-item" onclick="openDiabetesType(${type.id})">
            <img src="${type.cover}" alt="${type.name}" class="category-cover">
            <div class="p-3">
                <h3 class="text-sm font-semibold text-gray-800 mb-1">${type.name}</h3>
                <p class="text-xs text-gray-500 line-clamp-2">${type.desc}</p>
            </div>
        </div>
    `).join('');
}

// 打开文章详情
function openArticle(id) {
    window.location.href = `article.html?id=${id}`;
}

// 打开糖尿病类型详情
function openDiabetesType(id) {
    window.location.href = `diabetes.html?id=${id}`;
}

// 打开医生咨询弹窗
function openDoctorModal(doctorId) {
    // 先显示弹窗，避免后面报错导致点不开
    document.getElementById('doctorModal').style.display = 'flex';

    currentDoctor = window.serverDoctors.find(d => d.id == doctorId) || window.serverDoctors[0];
    if (!currentDoctor) return;

    document.getElementById('doctorInfo').innerHTML = `
        <div class="flex items-center mb-3">
            <img src="${currentDoctor.avatar}" alt="${currentDoctor.name}" class="w-14 h-14 rounded-full border-2 border-blue-500 mr-3">
            <div>
                <h4 class="font-bold text-gray-800">${currentDoctor.name}</h4>
                <p class="text-sm text-gray-500">${currentDoctor.title} · ${currentDoctor.department} · ${currentDoctor.hospital}</p>
            </div>
        </div>
        <p class="text-xs text-gray-600 bg-gray-50 p-2 rounded">${currentDoctor.intro}</p>
    `;
    document.getElementById('chatMessages').innerHTML = `
        <div class="flex justify-start">
            <div class="chat-bubble-doctor">
                <p class="text-sm text-gray-800">您好，我是${currentDoctor.name}医生，请问有什么可以帮您？</p>
            </div>
        </div>
    `;
}

// 关闭医生咨询弹窗
function closeDoctorModal() {
    document.getElementById('doctorModal').style.display = 'none';
    // 清空聊天记录和输入框，下次打开是全新对话
    document.getElementById('chatMessages').innerHTML = `
        <div class="flex justify-start">
            <div class="chat-bubble-doctor">
                <p class="text-sm text-gray-800">您好，我是医生，请问有什么可以帮您？</p>
            </div>
        </div>
    `;
    document.getElementById('chatInput').value = '';
}

// 发送医生消息
function sendDoctorMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    if (!message) return;

    const messagesContainer = document.getElementById('chatMessages');

    // 添加用户消息
    messagesContainer.innerHTML += `
        <div class="flex justify-end">
            <div class="chat-bubble-user">
                <p class="text-sm">${message}</p>
            </div>
        </div>
    `;
    input.value = '';
    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    // 模拟医生回复
    setTimeout(() => {
        API.chatWithDoctor(message, currentDoctor.id).then(res => {
            if (res.success) {
                messagesContainer.innerHTML += `
                    <div class="flex justify-start">
                        <div class="chat-bubble-doctor">
                            <p class="text-sm text-gray-800">${res.data.answer}</p>
                        </div>
                    </div>
                `;
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            }
        });
    }, 800);
}

// 回车发送
document.addEventListener('keypress', function(e) {
    if (e.key === 'Enter' && document.activeElement.id === 'chatInput') {
        sendDoctorMessage();
    }
});
