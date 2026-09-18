/**
 * 糖尿病类型详情页脚本
 */
window.onload = function () {
    const urlParams = new URLSearchParams(window.location.search);
    const typeId = urlParams.get('id') || 1;
    loadDiabetesType(typeId);
};

function loadDiabetesType(id) {
    API.getDiabetesTypeDetail(id).then(res => {
        if (res.success && res.data) {
            const type = res.data;
            document.getElementById('diabetesContent').innerHTML = `
                <div class="px-4 pt-4">
                    <img src="${type.cover}" alt="${type.name}" class="w-full h-44 object-cover rounded-xl mb-4">
                    <h1 class="text-xl font-bold text-gray-900 mb-2">${type.name}</h1>
                    <p class="text-sm text-gray-600 mb-6">${type.desc}</p>

                    <div class="bg-white rounded-xl p-4 mb-4 shadow-sm">
                        <h3 class="text-base font-bold text-gray-800 mb-3 flex items-center">
                            <i class="fas fa-dna text-blue-600 mr-2"></i>发病机制
                        </h3>
                        <p class="text-sm text-gray-600 leading-relaxed">${type.mechanism}</p>
                    </div>

                    <div class="bg-white rounded-xl p-4 mb-4 shadow-sm">
                        <h3 class="text-base font-bold text-gray-800 mb-3 flex items-center">
                            <i class="fas fa-stethoscope text-green-600 mr-2"></i>临床表现
                        </h3>
                        <div class="text-sm text-gray-600 leading-relaxed">
                            ${type.clinical.split('\n').map(p => p.trim() ? `<p class="mb-2">${p}</p>` : '').join('')}
                        </div>
                    </div>

                    <div class="bg-white rounded-xl p-4 mb-4 shadow-sm">
                        <h3 class="text-base font-bold text-gray-800 mb-3 flex items-center">
                            <i class="fas fa-prescription-bottle-alt text-purple-600 mr-2"></i>治疗方案
                        </h3>
                        <div class="text-sm text-gray-600 leading-relaxed">
                            ${type.treatment.split('\n').map(p => p.trim() ? `<p class="mb-2">${p}</p>` : '').join('')}
                        </div>
                    </div>

                    <div class="bg-blue-50 rounded-xl p-4 mb-4 border border-blue-100">
                        <h4 class="text-sm font-bold text-blue-800 mb-2 flex items-center">
                            <i class="fas fa-info-circle mr-2"></i>温馨提示
                        </h4>
                        <p class="text-xs text-blue-700 leading-relaxed">以上内容仅供参考，具体诊断和治疗请咨询专业医生。如有不适，请及时就医。</p>
                    </div>
                </div>
            `;
        }
    });
}
