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
    document.getElementById('dialogue-apply-template').addEventListener('click', applyDialogueTemplate);
    document.getElementById('dialogue-like').addEventListener('click', () => {
        sendFeedback('like');
    });
    document.getElementById('dialogue-dislike').addEventListener('click', () => {
        sendFeedback('dislike');
    });
}

async function loadDialogueItems() {
    try {
        const data = await getRandomItems(16);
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
                addItemToInput(item);
                updateApplyTemplateButton();
            }
        });
        
        container.appendChild(card);
    });
}

function addItemToInput(item) {
    const input = document.getElementById('dialogue-input');
    const currentValue = input.value.trim();
    const itemText = `《${item.title}》`;
    
    if (currentValue) {
        // 如果输入框已有内容，追加商品名称
        input.value = currentValue + ' ' + itemText;
    } else {
        // 如果输入框为空，直接添加商品名称
        input.value = itemText;
    }
    
    // 聚焦到输入框末尾
    input.focus();
    input.setSelectionRange(input.value.length, input.value.length);
}

function updateApplyTemplateButton() {
    const applyBtn = document.getElementById('dialogue-apply-template');
    if (dialogueSelectedItems.length > 0) {
        applyBtn.style.display = 'inline-block';
    } else {
        applyBtn.style.display = 'none';
    }
}

async function applyDialogueTemplate() {
    if (dialogueSelectedItems.length === 0) {
        alert('请先选择商品');
        return;
    }
    
    showLoading();
    try {
        const history = dialogueSelectedItems.map(item => item.parent_asin);
        const data = await initDialogue(history);
        dialogueMessages = data.messages;
        
        // 清空输入框和已选商品
        document.getElementById('dialogue-input').value = '';
        dialogueSelectedItems = [];
        updateApplyTemplateButton();
        
        renderDialogueMessages();
    } catch (error) {
        alert('应用模板失败：' + error.message);
    } finally {
        hideLoading();
    }
}

function extractItemsFromMessage(message) {
    // 从消息中提取商品名称（《xxx》格式）
    const itemPattern = /《([^》]+)》/g;
    const matches = [];
    let match;
    while ((match = itemPattern.exec(message)) !== null) {
        matches.push(match[1]);
    }
    
    // 从已选商品中查找匹配的商品
    const extractedItems = [];
    matches.forEach(title => {
        const item = dialogueCurrentItems.find(i => i.title === title) ||
                     dialogueSelectedItems.find(i => i.title === title);
        if (item && !extractedItems.find(i => i.parent_asin === item.parent_asin)) {
            extractedItems.push(item);
        }
    });
    
    return extractedItems;
}

async function sendMessage() {
    const input = document.getElementById('dialogue-input');
    const message = input.value.trim();
    
    if (!message && dialogueMessages.length === 0) {
        alert('请先选择商品或输入消息');
        return;
    }
    
    // 如果这是第一条消息，需要初始化对话
    if (dialogueMessages.length === 0) {
        // 从输入框和已选商品中提取商品信息
        const itemsFromMessage = extractItemsFromMessage(message || '');
        const allItems = [...dialogueSelectedItems, ...itemsFromMessage];
        
        // 去重
        const uniqueItems = [];
        allItems.forEach(item => {
            if (!uniqueItems.find(i => i.parent_asin === item.parent_asin)) {
                uniqueItems.push(item);
            }
        });
        
        if (uniqueItems.length > 0) {
            // 使用商品初始化对话
            showLoading();
            try {
                const history = uniqueItems.map(item => item.parent_asin);
                const initData = await initDialogue(history);
                dialogueMessages = initData.messages;
                
                // 如果输入框中有额外文字（除了商品名称），添加为用户消息
                let remainingMessage = message;
                uniqueItems.forEach(item => {
                    remainingMessage = remainingMessage.replace(`《${item.title}》`, '').trim();
                });
                
                if (remainingMessage) {
                    dialogueMessages.push({ role: 'user', content: remainingMessage });
                    // 发送这条消息
                    const data = await sendDialogueMessage(dialogueMessages);
                    dialogueMessages.push({ role: 'assistant', content: data.response });
                }
                
                // 清空输入框和已选商品
                input.value = '';
                dialogueSelectedItems = [];
                updateApplyTemplateButton();
                
                renderDialogueMessages();
            } catch (error) {
                alert('发送消息失败：' + error.message);
            } finally {
                hideLoading();
            }
            return;
        } else if (message) {
            // 如果没有商品，但有消息，直接发送
            dialogueMessages.push({ role: 'user', content: message });
            input.value = '';
            
            showLoading();
            try {
                const data = await sendDialogueMessage(dialogueMessages);
                dialogueMessages.push({ role: 'assistant', content: data.response });
                renderDialogueMessages();
            } catch (error) {
                alert('发送消息失败：' + error.message);
                dialogueMessages.pop();
            } finally {
                hideLoading();
            }
            return;
        }
    }
    
    // 普通消息发送（对话已初始化）
    if (message) {
        dialogueMessages.push({ role: 'user', content: message });
        input.value = '';
        
        // 清空已选商品（已添加到消息中）
        dialogueSelectedItems = [];
        updateApplyTemplateButton();
    }
    
    showLoading();
    try {
        const data = await sendDialogueMessage(dialogueMessages);
        dialogueMessages.push({ role: 'assistant', content: data.response });
        renderDialogueMessages();
    } catch (error) {
        alert('发送消息失败：' + error.message);
        if (message) {
            dialogueMessages.pop(); // 移除失败的消息
        }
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

