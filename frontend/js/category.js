/**
 * 功能3：基于兴趣的推荐
 */
import { getCategoryTypes, queryCategory, normalizeCategoryInput } from './api.js';
import { showLoading, hideLoading, handleError } from './utils.js';

let categoryMessages = [];
let categoryTypes = [];

export function initCategoryTab() {
    loadCategoryTypes();
    setupCategoryEventListeners();
}

function setupCategoryEventListeners() {
    document.getElementById('category-send').addEventListener('click', sendCategoryMessage);
    document.getElementById('category-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendCategoryMessage();
        }
    });
    document.getElementById('category-select').addEventListener('change', (e) => {
        if (e.target.value) {
            sendCategoryQuery(e.target.value);
        }
    });
    document.getElementById('category-more').addEventListener('click', () => {
        sendCategoryFeedback('more');
    });
    document.getElementById('category-change').addEventListener('click', () => {
        showCategoryChangeModal();
    });
    
    // 换类型模态框相关事件
    const changeModal = document.getElementById('category-change-modal');
    const changeModalClose = document.getElementById('category-change-modal-close');
    const changeModalCancel = document.getElementById('category-change-cancel');
    const changeModalConfirm = document.getElementById('category-change-confirm');
    
    changeModalClose.addEventListener('click', () => {
        changeModal.style.display = 'none';
    });
    
    changeModalCancel.addEventListener('click', () => {
        changeModal.style.display = 'none';
    });
    
    changeModalConfirm.addEventListener('click', () => {
        const select = document.getElementById('category-change-select');
        if (select.value) {
            sendCategoryFeedback('change', select.value);
            changeModal.style.display = 'none';
        } else {
            handleError('请先选择类型');
        }
    });
    
    // 点击模态框外部关闭
    window.addEventListener('click', (e) => {
        if (e.target === changeModal) {
            changeModal.style.display = 'none';
        }
    });
}

async function loadCategoryTypes() {
    try {
        const data = await getCategoryTypes();
        categoryTypes = data.types;
        
        // 填充主选择框
        const select = document.getElementById('category-select');
        select.innerHTML = '<option value="">请选择类型...</option>';
        categoryTypes.forEach(type => {
            const option = document.createElement('option');
            option.value = type;
            option.textContent = type;
            select.appendChild(option);
        });
        
        // 填充换类型模态框的选择框
        const changeSelect = document.getElementById('category-change-select');
        changeSelect.innerHTML = '<option value="">请选择类型...</option>';
        categoryTypes.forEach(type => {
            const option = document.createElement('option');
            option.value = type;
            option.textContent = type;
            changeSelect.appendChild(option);
        });
    } catch (error) {
        console.error('加载类型失败：', error);
    }
}

function showCategoryChangeModal() {
    const modal = document.getElementById('category-change-modal');
    modal.style.display = 'block';
    // 重置选择
    document.getElementById('category-change-select').value = '';
}

async function sendCategoryQuery(category) {
    showLoading();
    try {
        // 使用模板函数生成消息
        const normalizeResult = await normalizeCategoryInput(category, 'query');
        const message = normalizeResult.normalized_input;
        
        categoryMessages = [
            { role: 'user', content: message }
        ];
        
        const data = await queryCategory(categoryMessages, null, category);
        categoryMessages.push({ role: 'assistant', content: data.response });
        renderCategoryMessages();
    } catch (error) {
        handleError(error, '查询失败');
    } finally {
        hideLoading();
    }
}

async function sendCategoryMessage() {
    const input = document.getElementById('category-input');
    const message = input.value.trim();
    
    if (!message) {
        return;
    }
    
    categoryMessages.push({ role: 'user', content: message });
    input.value = '';
    
    showLoading();
    try {
        const data = await queryCategory(categoryMessages);
        categoryMessages.push({ role: 'assistant', content: data.response });
        renderCategoryMessages();
    } catch (error) {
        handleError(error, '发送消息失败');
        categoryMessages.pop();
    } finally {
        hideLoading();
    }
}

async function sendCategoryFeedback(type, newCategory = null) {
    if (categoryMessages.length === 0) {
        handleError('请先选择类型并开始对话');
        return;
    }
    
    showLoading();
    try {
        let message;
        if (type === 'more') {
            // 调用后端API获取"更多推荐"的随机模板
            const normalizeResult = await normalizeCategoryInput('', 'more');
            message = normalizeResult.normalized_input;
        } else if (type === 'change' && newCategory) {
            // 调用后端API获取"换类型"的随机模板
            const normalizeResult = await normalizeCategoryInput(newCategory, 'change');
            message = normalizeResult.normalized_input;
        } else {
            hideLoading();
            return;
        }
        
        categoryMessages.push({ role: 'user', content: message });
        
        const data = await queryCategory(categoryMessages, null, newCategory);
        categoryMessages.push({ role: 'assistant', content: data.response });
        renderCategoryMessages();
    } catch (error) {
        handleError(error, '发送反馈失败');
        // 如果规范化失败，移除刚才添加的消息
        if (categoryMessages.length > 0 && categoryMessages[categoryMessages.length - 1].role === 'user') {
            categoryMessages.pop();
        }
    } finally {
        hideLoading();
    }
}

function renderCategoryMessages() {
    const container = document.getElementById('category-messages');
    container.innerHTML = '';
    
    categoryMessages.forEach(msg => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${msg.role}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = msg.content;
        
        messageDiv.appendChild(contentDiv);
        container.appendChild(messageDiv);
    });
    
    // 滚动到底部
    container.scrollTop = container.scrollHeight;
}


