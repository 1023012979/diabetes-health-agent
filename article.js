/**
 * 文章详情页脚本
 */
window.onload = function () {
    const urlParams = new URLSearchParams(window.location.search);
    const articleId = urlParams.get('id') || 1;
    loadArticle(articleId);
};

function loadArticle(id) {
    API.getArticleDetail(id).then(res => {
        if (res.success && res.data) {
            const article = res.data;
            document.getElementById('articleContent').innerHTML = `
                <div class="px-4 pt-4">
                    <img src="${article.cover}" alt="${article.title}" class="w-full h-48 object-cover rounded-xl mb-4">
                    <h1 class="text-xl font-bold text-gray-900 mb-3">${article.title}</h1>
                    <div class="flex items-center text-sm text-gray-500 mb-4 pb-4 border-b border-gray-200">
                        <span class="mr-4"><i class="fas fa-user mr-1"></i>${article.author}</span>
                        <span class="mr-4"><i class="fas fa-calendar mr-1"></i>${article.date}</span>
                        <span><i class="fas fa-eye mr-1"></i>${article.views} 浏览</span>
                    </div>
                    <div class="article-body text-gray-700 leading-relaxed text-sm">
                        ${article.content.split('\n').map(p => p.trim() ? `<p class="mb-3">${p}</p>` : '').join('')}
                    </div>
                </div>
                <div class="px-4 mt-6 flex justify-around items-center py-4 bg-white rounded-t-xl shadow-lg">
                    <button class="flex flex-col items-center text-gray-500 hover:text-red-500 transition" onclick="likeArticle()">
                        <i class="far fa-heart text-xl mb-1"></i>
                        <span class="text-xs">点赞</span>
                    </button>
                    <button class="flex flex-col items-center text-gray-500 hover:text-blue-500 transition">
                        <i class="far fa-comment text-xl mb-1"></i>
                        <span class="text-xs">评论</span>
                    </button>
                    <button class="flex flex-col items-center text-gray-500 hover:text-green-500 transition">
                        <i class="far fa-bookmark text-xl mb-1"></i>
                        <span class="text-xs">收藏</span>
                    </button>
                    <button class="flex flex-col items-center text-gray-500 hover:text-purple-500 transition">
                        <i class="fas fa-share-alt text-xl mb-1"></i>
                        <span class="text-xs">分享</span>
                    </button>
                </div>
            `;
        }
    });
}

function likeArticle() {
    const btn = event.currentTarget;
    const icon = btn.querySelector('i');
    if (icon.classList.contains('far')) {
        icon.classList.remove('far');
        icon.classList.add('fas');
        btn.classList.add('text-red-500');
        Utils.showToast('点赞成功');
    } else {
        icon.classList.remove('fas');
        icon.classList.add('far');
        btn.classList.remove('text-red-500');
    }
}
