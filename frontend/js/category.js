/**
 * 功能3：基于兴趣的推荐
 */
import { getCategoryTypes, queryCategory } from './api.js';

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
        const select = document.getElementById('category-select');
        if (select.value) {
            sendCategoryFeedback('change', select.value);
        } else {
            alert('请先选择类型');
        }
    });
}

async function loadCategoryTypes() {
    try {
        const data = await getCategoryTypes();
        categoryTypes = data.types;
        
        const select = document.getElementById('category-select');
        select.innerHTML = '<option value="">请选择类型...</option>';
        categoryTypes.forEach(type => {
            const option = document.createElement('option');
            option.value = type;
            option.textContent = type;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('加载类型失败：', error);
    }
}

async function sendCategoryQuery(category) {
    const message = `我想看${category}类型的电影。`;
    categoryMessages = [
        { role: 'user', content: message }
    ];
    
    showLoading();
    try {
        const data = await queryCategory(categoryMessages, null, category);
        categoryMessages.push({ role: 'assistant', content: data.response });
        renderCategoryMessages();
    } catch (error) {
        alert('查询失败：' + error.message);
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
        alert('发送消息失败：' + error.message);
        categoryMessages.pop();
    } finally {
        hideLoading();
    }
}

async function sendCategoryFeedback(type, newCategory = null) {
    if (categoryMessages.length === 0) {
        alert('请先选择类型并开始对话');
        return;
    }
    
    let message;
    if (type === 'more') {
        message = '还有更多推荐吗？';
    } else if (type === 'change' && newCategory) {
        message = `我想换一个类型，看看${newCategory}。`;
    } else {
        return;
    }
    
    categoryMessages.push({ role: 'user', content: message });
    showLoading();
    
    try {
        const data = await queryCategory(categoryMessages, null, newCategory);
        categoryMessages.push({ role: 'assistant', content: data.response });
        renderCategoryMessages();
    } catch (error) {
        alert('发送反馈失败：' + error.message);
        categoryMessages.pop();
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

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

