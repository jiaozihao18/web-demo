/**
 * 公共工具函数
 */

/**
 * 显示加载状态
 */
export function showLoading() {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.classList.remove('hidden');
    }
}

/**
 * 隐藏加载状态
 */
export function hideLoading() {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.classList.add('hidden');
    }
}

/**
 * 统一的错误处理函数（保持简单）
 * @param {Error|string} error - 错误对象或错误消息
 * @param {string} defaultMessage - 默认错误消息
 */
export function handleError(error, defaultMessage = '操作失败') {
    const message = error?.message || error || defaultMessage;
    alert(message);
    console.error('Error:', error);
}
