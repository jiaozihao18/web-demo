/**
 * 功能1：序列推荐
 */
import { getRandomItems, recommendSequence, recommendWithReason } from './api.js';

let selectedItems = [];
let currentItems = [];

// 初始化
export function initSequence() {
    loadItems();
    setupEventListeners();
}

function setupEventListeners() {
    document.getElementById('refresh-items').addEventListener('click', loadItems);
    document.getElementById('generate-recommend').addEventListener('click', generateRecommend);
    document.getElementById('generate-reason').addEventListener('click', generateReason);
    
    // 推荐理由模态框关闭
    const modal = document.getElementById('reason-modal');
    const closeBtn = modal.querySelector('.close');
    closeBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });
    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
}

async function loadItems() {
    showLoading();
    try {
        const data = await getRandomItems(16);
        currentItems = data.items;
        renderItems(data.items, 'item-selection', true);
    } catch (error) {
        alert('加载商品失败：' + error.message);
    } finally {
        hideLoading();
    }
}

function renderItems(items, containerId, selectable = false) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';
    
    items.forEach(item => {
        const card = document.createElement('div');
        card.className = 'item-card';
        card.dataset.parentAsin = item.parent_asin;
        
        const img = document.createElement('img');
        img.src = item.image_url || 'https://via.placeholder.com/150?text=No+Image';
        img.alt = item.title;
        img.onerror = function() {
            this.src = 'https://via.placeholder.com/150?text=No+Image';
        };
        
        const title = document.createElement('div');
        title.className = 'item-title';
        title.textContent = item.title || '未知商品';
        
        card.appendChild(img);
        card.appendChild(title);
        
        if (selectable) {
            card.addEventListener('click', () => selectItem(item));
        }
        
        // 悬停显示详情
        card.addEventListener('mouseenter', (e) => {
            showTooltip(e.target, item);
        });
        
        container.appendChild(card);
    });
}

function selectItem(item) {
    if (!selectedItems.find(i => i.parent_asin === item.parent_asin)) {
        selectedItems.push(item);
        renderHistory();
    }
}

function renderHistory() {
    const container = document.getElementById('history-sequence');
    container.innerHTML = '';
    
    selectedItems.forEach((item, index) => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        
        const title = document.createElement('span');
        title.textContent = item.title || '未知商品';
        
        const removeBtn = document.createElement('button');
        removeBtn.className = 'remove-btn';
        removeBtn.textContent = '×';
        removeBtn.addEventListener('click', () => {
            selectedItems.splice(index, 1);
            renderHistory();
        });
        
        historyItem.appendChild(title);
        historyItem.appendChild(removeBtn);
        container.appendChild(historyItem);
    });
}

function showTooltip(element, item) {
    // 简单的tooltip实现
    const tooltip = document.createElement('div');
    tooltip.style.cssText = `
        position: absolute;
        background: rgba(0, 0, 0, 0.9);
        color: white;
        padding: 10px;
        border-radius: 5px;
        z-index: 1000;
        max-width: 300px;
        font-size: 0.9em;
    `;
    tooltip.innerHTML = `<strong>${item.title}</strong><br>${item.story || '暂无描述'}`;
    
    const rect = element.getBoundingClientRect();
    tooltip.style.left = rect.left + 'px';
    tooltip.style.top = (rect.bottom + 5) + 'px';
    
    document.body.appendChild(tooltip);
    
    element.addEventListener('mouseleave', () => {
        document.body.removeChild(tooltip);
    }, { once: true });
}

async function generateRecommend() {
    if (selectedItems.length === 0) {
        alert('请先选择商品');
        return;
    }
    
    showLoading();
    try {
        const history = selectedItems.map(item => item.parent_asin);
        const data = await recommendSequence(history, 5);
        renderItems(data.recommendations, 'recommendations', false);
    } catch (error) {
        alert('生成推荐失败：' + error.message);
    } finally {
        hideLoading();
    }
}

async function generateReason() {
    if (selectedItems.length === 0) {
        alert('请先选择商品');
        return;
    }
    
    showLoading();
    try {
        const history = selectedItems.map(item => item.parent_asin);
        const data = await recommendWithReason(history);
        
        const modal = document.getElementById('reason-modal');
        const content = document.getElementById('reason-content');
        const itemCard = document.getElementById('reason-item');
        
        content.innerHTML = `<p style="font-size: 1.1em; line-height: 1.6;">${data.reason || '暂无推荐理由'}</p>`;
        
        if (data.recommended_item) {
            const item = data.recommended_item;
            itemCard.innerHTML = `
                <div style="display: flex; gap: 15px; align-items: center;">
                    <img src="${item.image_url || 'https://via.placeholder.com/100'}" 
                         style="width: 100px; height: 100px; object-fit: cover; border-radius: 8px;">
                    <div>
                        <h3>${item.title}</h3>
                        <p style="color: #666; margin-top: 5px;">${item.story || '暂无描述'}</p>
                    </div>
                </div>
            `;
        } else {
            itemCard.innerHTML = '';
        }
        
        modal.style.display = 'block';
    } catch (error) {
        alert('生成推荐理由失败：' + error.message);
    } finally {
        hideLoading();
    }
}

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

