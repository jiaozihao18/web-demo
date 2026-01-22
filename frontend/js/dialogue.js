/**
 * 功能2：对话式推荐
 */
import { getRandomItems, initDialogue, sendDialogueMessage } from './api.js';

let dialogueMessages = [];
let dialogueSelectedItems = [];
let dialogueCurrentItems = [];

export function initDialogueTab() {
    loadDialogueItems();
    setupDialogueEventListeners();
}

function setupDialogueEventListeners() {
    document.getElementById('dialogue-send').addEventListener('click', sendMessage);
    document.getElementById('dialogue-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    document.getElementById('dialogue-refresh-items').addEventListener('click', () => {
        document.getElementById('dialogue-item-selection').style.display = 
            document.getElementById('dialogue-item-selection').style.display === 'none' ? 'grid' : 'none';
    });
    document.getElementById('dialogue-like').addEventListener('click', () => {
        sendFeedback('like');
    });
    document.getElementById('dialogue-dislike').addEventListener('click', () => {
        sendFeedback('dislike');
    });
}

async function loadDialogueItems() {
    try {
        const data = await getRandomItems(12);
        dialogueCurrentItems = data.items;
        renderDialogueItems(data.items);
    } catch (error) {
        console.error('加载商品失败：', error);
    }
}

function renderDialogueItems(items) {
    const container = document.getElementById('dialogue-item-selection');
    container.innerHTML = '';
    container.style.display = 'none';
    
    items.forEach(item => {
        const card = document.createElement('div');
        card.className = 'item-card item-card-small';
        card.dataset.parentAsin = item.parent_asin;
        
        const img = document.createElement('img');
        img.src = item.image_url || 'https://via.placeholder.com/100?text=No+Image';
        img.alt = item.title;
        img.onerror = function() {
            this.src = 'https://via.placeholder.com/100?text=No+Image';
        };
        
        const title = document.createElement('div');
        title.className = 'item-title';
        title.textContent = item.title || '未知商品';
        
        card.appendChild(img);
        card.appendChild(title);
        
        card.addEventListener('click', () => {
            if (!dialogueSelectedItems.find(i => i.parent_asin === item.parent_asin)) {
                dialogueSelectedItems.push(item);
                if (dialogueSelectedItems.length >= 3) {
                    initDialogueFromItems();
                }
            }
        });
        
        container.appendChild(card);
    });
}

async function initDialogueFromItems() {
    if (dialogueSelectedItems.length < 3) {
        alert('请至少选择3个商品');
        return;
    }
    
    showLoading();
    try {
        const history = dialogueSelectedItems.map(item => item.parent_asin);
        const data = await initDialogue(history);
        dialogueMessages = data.messages;
        dialogueSelectedItems = [];
        renderDialogueMessages();
    } catch (error) {
        alert('初始化对话失败：' + error.message);
    } finally {
        hideLoading();
    }
}

async function sendMessage() {
    const input = document.getElementById('dialogue-input');
    const message = input.value.trim();
    
    if (!message && dialogueMessages.length === 0) {
        alert('请先选择商品或输入消息');
        return;
    }
    
    if (message) {
        dialogueMessages.push({ role: 'user', content: message });
        input.value = '';
    }
    
    showLoading();
    try {
        const data = await sendDialogueMessage(dialogueMessages);
        dialogueMessages.push({ role: 'assistant', content: data.response });
        renderDialogueMessages();
        
        // 如果有推荐商品，添加到消息中
        if (data.recommendations && data.recommendations.length > 0) {
            // 推荐商品会在renderDialogueMessages中显示
        }
    } catch (error) {
        alert('发送消息失败：' + error.message);
        dialogueMessages.pop(); // 移除失败的消息
    } finally {
        hideLoading();
    }
}

async function sendFeedback(type) {
    if (dialogueMessages.length === 0) {
        alert('请先初始化对话');
        return;
    }
    
    // 获取最后一个助手推荐的商品标题
    const lastAssistantMessage = [...dialogueMessages].reverse().find(m => m.role === 'assistant');
    if (!lastAssistantMessage) {
        alert('请先等待助手推荐');
        return;
    }
    
    // 简单的反馈消息
    const feedback = type === 'like' ? '不错，再推荐一些类似的。' : '我不太喜欢，换一个吧。';
    
    dialogueMessages.push({ role: 'user', content: feedback });
    showLoading();
    
    try {
        const data = await sendDialogueMessage(dialogueMessages);
        dialogueMessages.push({ role: 'assistant', content: data.response });
        renderDialogueMessages();
    } catch (error) {
        alert('发送反馈失败：' + error.message);
        dialogueMessages.pop();
    } finally {
        hideLoading();
    }
}

function renderDialogueMessages() {
    const container = document.getElementById('dialogue-messages');
    container.innerHTML = '';
    
    dialogueMessages.forEach((msg, index) => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${msg.role}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = msg.content;
        
        messageDiv.appendChild(contentDiv);
        
        // 如果是助手消息，尝试提取并显示推荐商品
        if (msg.role === 'assistant') {
            const recommendations = extractRecommendationsFromMessage(msg.content);
            if (recommendations.length > 0) {
                const recDiv = document.createElement('div');
                recDiv.className = 'message-recommendations';
                recommendations.forEach(sid => {
                    // 这里可以显示商品卡片，但需要先获取商品信息
                    // 简化处理，只显示文本
                });
                messageDiv.appendChild(recDiv);
            }
        }
        
        container.appendChild(messageDiv);
    });
    
    // 滚动到底部
    container.scrollTop = container.scrollHeight;
}

function extractRecommendationsFromMessage(message) {
    // 简单的提取semantic_id（格式：商品12345）
    const matches = message.match(/商品(\d+)/g);
    return matches ? matches.map(m => m.replace('商品', '')) : [];
}

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

