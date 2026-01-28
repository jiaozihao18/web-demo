/**
 * 功能2：对话式推荐
 */
import { getRandomItems, initDialogue, sendDialogueMessage, normalizeDialogueInput } from './api.js';
import { showLoading, hideLoading, handleError } from './utils.js';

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
    document.getElementById('dialogue-refresh-items').addEventListener('click', async () => {
        const container = document.getElementById('dialogue-item-selection');
        // 刷新商品列表
        await loadDialogueItems();
        // 显示商品选择列表
        container.style.display = container.style.display === 'none' ? 'grid' : 'grid';
    });
    document.getElementById('dialogue-clear').addEventListener('click', clearDialogue);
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
        handleError('请先选择商品');
        return;
    }
    
    showLoading();
    try {
        // 先调用规范化接口获取模板化的输入
        const selectedAsins = dialogueSelectedItems.map(item => item.parent_asin);
        const normalizeResult = await normalizeDialogueInput('', selectedAsins, 'history');
        
        // 使用规范化后的输入初始化对话
        const history = dialogueSelectedItems.map(item => item.parent_asin);
        const data = await initDialogue(history);
        dialogueMessages = data.messages;
        
        // 清空输入框和已选商品
        document.getElementById('dialogue-input').value = '';
        dialogueSelectedItems = [];
        updateApplyTemplateButton();
        
        renderDialogueMessages();
    } catch (error) {
        handleError(error, '应用模板失败');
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

function replaceItemNamesWithSid(message, selectedItems, currentItems) {
    /**
     * 将消息中的商品名称替换为sid
     * 优先使用已选商品，然后使用当前商品列表
     */
    let processedMessage = message;
    
    // 合并已选商品和当前商品列表
    const allItems = [...selectedItems, ...currentItems];
    
    // 去重（按parent_asin）
    const uniqueItems = [];
    const seenAsins = new Set();
    allItems.forEach(item => {
        if (!seenAsins.has(item.parent_asin)) {
            seenAsins.add(item.parent_asin);
            uniqueItems.push(item);
        }
    });
    
    // 替换商品名称（《标题》格式）为商品sid
    uniqueItems.forEach(item => {
        const titlePattern = new RegExp(`《${item.title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}》`, 'g');
        if (item.semantic_id) {
            processedMessage = processedMessage.replace(titlePattern, `商品${item.semantic_id}`);
        }
    });
    
    return processedMessage;
}

async function sendMessage() {
    const input = document.getElementById('dialogue-input');
    let message = input.value.trim();
    
    if (!message && dialogueMessages.length === 0) {
        handleError('请先选择商品或输入消息');
        return;
    }
    
    // 将用户输入中的商品名称替换为sid
    if (message) {
        message = replaceItemNamesWithSid(message, dialogueSelectedItems, dialogueCurrentItems);
    }
    
    // 如果这是第一条消息，直接发送，不使用模板
    if (dialogueMessages.length === 0) {
        if (message) {
            dialogueMessages.push({ role: 'user', content: message });
            input.value = '';
            
            // 清空已选商品（已添加到消息中）
            dialogueSelectedItems = [];
            updateApplyTemplateButton();
            
            showLoading();
            try {
                const data = await sendDialogueMessage(dialogueMessages);
                dialogueMessages.push({ role: 'assistant', content: data.response });
                renderDialogueMessages();
            } catch (error) {
                handleError(error, '发送消息失败');
                dialogueMessages.pop();
            } finally {
                hideLoading();
            }
        }
        return;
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
        handleError(error, '发送消息失败');
        if (message) {
            dialogueMessages.pop(); // 移除失败的消息
        }
    } finally {
        hideLoading();
    }
}

async function sendFeedback(type) {
    if (dialogueMessages.length === 0) {
        handleError('请先初始化对话');
        return;
    }
    
    // 获取最后一个助手推荐的商品标题
    const lastAssistantMessage = [...dialogueMessages].reverse().find(m => m.role === 'assistant');
    if (!lastAssistantMessage) {
        handleError('请先等待助手推荐');
        return;
    }
    
    showLoading();
    try {
        // 调用规范化接口获取随机模板
        const inputType = type === 'like' ? 'feedback_like' : 'feedback_dislike';
        const normalizeResult = await normalizeDialogueInput(lastAssistantMessage.content, null, inputType);
        const feedback = normalizeResult.normalized_input;
        
        dialogueMessages.push({ role: 'user', content: feedback });
        
        const data = await sendDialogueMessage(dialogueMessages);
        dialogueMessages.push({ role: 'assistant', content: data.response });
        renderDialogueMessages();
    } catch (error) {
        handleError(error, '发送反馈失败');
        // 如果规范化失败，移除刚才添加的消息
        if (dialogueMessages.length > 0 && dialogueMessages[dialogueMessages.length - 1].role === 'user') {
            dialogueMessages.pop();
        }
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

function clearDialogue() {
    if (dialogueMessages.length === 0) {
        return;
    }
    
    if (confirm('确定要清空所有对话记录吗？')) {
        dialogueMessages = [];
        dialogueSelectedItems = [];
        document.getElementById('dialogue-input').value = '';
        updateApplyTemplateButton();
        renderDialogueMessages();
    }
}


