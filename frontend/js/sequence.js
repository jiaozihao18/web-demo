/**
 * 功能1：序列推荐
 */
import { getRandomItems, recommendSequence, recommendWithReason, getSampleSequences, judgeRecommendations } from './api.js';

let selectedItems = [];
let currentItems = [];
let sampleSequences = [];
let lastRecommendations = { llm4rec: null, recbole: null };

// 初始化
export function initSequence() {
    setupEventListeners();
    // 延迟一下确保DOM完全渲染
    setTimeout(() => {
        loadItems();
        loadSampleSequences();
    }, 100);
}

function setupEventListeners() {
    try {
        const refreshItemsBtn = document.getElementById('refresh-items');
        if (refreshItemsBtn) {
            refreshItemsBtn.addEventListener('click', loadItems);
        }
        
        const generateRecommendBtn = document.getElementById('generate-recommend');
        if (generateRecommendBtn) {
            generateRecommendBtn.addEventListener('click', generateRecommend);
        }
        
        const generateReasonBtn = document.getElementById('generate-reason');
        if (generateReasonBtn) {
            generateReasonBtn.addEventListener('click', generateReason);
        }
        
        const judgeBtn = document.getElementById('judge-recommendations');
        if (judgeBtn) {
            judgeBtn.addEventListener('click', generateJudge);
        }
        
        const refreshSampleBtn = document.getElementById('refresh-sample-sequences');
        if (refreshSampleBtn) {
            refreshSampleBtn.addEventListener('click', loadSampleSequences);
        }
        
        const clearHistoryBtn = document.getElementById('clear-history');
        if (clearHistoryBtn) {
            clearHistoryBtn.addEventListener('click', clearHistory);
        }
        
        // 推荐理由模态框关闭
        const modal = document.getElementById('reason-modal');
        if (modal) {
            const closeBtn = modal.querySelector('.close');
            if (closeBtn) {
                closeBtn.addEventListener('click', () => {
                    modal.style.display = 'none';
                });
            }
            window.addEventListener('click', (e) => {
                if (e.target === modal) {
                    modal.style.display = 'none';
                }
            });
        }
    } catch (error) {
        // 静默处理错误
    }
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
    const countElement = document.getElementById('history-count');
    const clearBtn = document.getElementById('clear-history');
    
    if (!container) {
        return;
    }
    
    container.innerHTML = '';
    
    // 更新计数
    if (countElement) {
        countElement.textContent = `${selectedItems.length} 个商品`;
    }
    
    // 控制清空按钮显示
    if (clearBtn) {
        if (selectedItems.length > 0) {
            clearBtn.style.display = 'inline-block';
        } else {
            clearBtn.style.display = 'none';
        }
    }
    
    if (selectedItems.length === 0) {
        container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 40px; color: #999; font-style: italic;">暂无商品，请从上方选择商品或点击示例序列加载</div>';
        return;
    }
    
    // 使用和商品选择区相同的卡片样式
    selectedItems.forEach((item, index) => {
        const card = document.createElement('div');
        card.className = 'item-card history-item-card';
        card.dataset.parentAsin = item.parent_asin;
        card.style.position = 'relative';
        
        // 删除按钮
        const removeBtn = document.createElement('button');
        removeBtn.className = 'history-remove-btn';
        removeBtn.innerHTML = '×';
        removeBtn.title = '移除';
        removeBtn.addEventListener('click', (e) => {
            e.stopPropagation(); // 阻止事件冒泡
            selectedItems.splice(index, 1);
            renderHistory();
        });
        
        // 商品图片
        const img = document.createElement('img');
        img.src = item.image_url || 'https://via.placeholder.com/150?text=No+Image';
        img.alt = item.title;
        img.onerror = function() {
            this.src = 'https://via.placeholder.com/150?text=No+Image';
        };
        
        // 商品标题
        const title = document.createElement('div');
        title.className = 'item-title';
        title.textContent = item.title || '未知商品';
        
        // 序号标签
        const orderLabel = document.createElement('div');
        orderLabel.className = 'history-order-label';
        orderLabel.textContent = index + 1;
        
        card.appendChild(removeBtn);
        card.appendChild(orderLabel);
        card.appendChild(img);
        card.appendChild(title);
        
        // 悬停显示详情
        card.addEventListener('mouseenter', (e) => {
            showTooltip(e.target, item);
        });
        
        container.appendChild(card);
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

function clearHistory() {
    selectedItems = [];
    renderHistory();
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
        
        // 保存推荐结果用于后续评比
        lastRecommendations.llm4rec = null;
        lastRecommendations.recbole = null;
        
        // 渲染 LLM4Rec 推荐结果
        if (data.llm_recommendations && data.llm_recommendations.length > 0) {
            renderItems(data.llm_recommendations, 'llm-recommendations', false);
            lastRecommendations.llm4rec = data.llm_recommendations[0];
        } else if (data.recommendations && data.recommendations.length > 0) {
            // 兼容旧格式
            renderItems(data.recommendations, 'llm-recommendations', false);
            lastRecommendations.llm4rec = data.recommendations[0];
        }
        
        // 渲染 RecBole 序列模型推荐结果
        if (data.recbole_recommendations && data.recbole_recommendations.length > 0) {
            renderItems(data.recbole_recommendations, 'recbole-recommendations', false);
            lastRecommendations.recbole = data.recbole_recommendations[0];
        } else {
            // 如果没有结果，显示提示
            const container = document.getElementById('recbole-recommendations');
            if (container) {
                container.innerHTML = '<div style="text-align: center; padding: 20px; color: #999;">序列模型暂不可用</div>';
            }
        }
    } catch (error) {
        alert('生成推荐失败：' + error.message);
    } finally {
        hideLoading();
    }
}

async function generateJudge() {
    if (selectedItems.length === 0) {
        alert('请先选择商品并生成推荐');
        return;
    }
    
    if (!lastRecommendations.llm4rec && !lastRecommendations.recbole) {
        alert('请先生成推荐结果');
        return;
    }
    
    showLoading();
    try {
        const history = selectedItems.map(item => item.parent_asin);
        const result = await judgeRecommendations(history, lastRecommendations.llm4rec, lastRecommendations.recbole);
        
        // 显示评比结果
        displayJudgeResult(result);
    } catch (error) {
        alert('评比失败：' + error.message);
    } finally {
        hideLoading();
    }
}

function displayJudgeResult(result) {
    // 查找推荐结果区域
    const recommendationsSection = document.querySelector('.section:has(#llm-recommendations)');
    if (!recommendationsSection) {
        alert('无法找到显示区域');
        return;
    }
    
    // 查找或创建评比结果容器
    let judgeDiv = document.getElementById('judge-result');
    if (!judgeDiv) {
        judgeDiv = document.createElement('div');
        judgeDiv.id = 'judge-result';
        judgeDiv.className = 'judge-result-container';
        recommendationsSection.appendChild(judgeDiv);
    }
    
    if (result.error) {
        judgeDiv.innerHTML = `<div style="padding: 20px; color: #ff4757;">错误: ${result.error}</div>`;
        return;
    }
    
    let html = '<div style="background: #f8f9fa; border-radius: 12px; padding: 20px; margin-top: 20px;">';
    html += '<h3 style="margin-bottom: 20px; color: #667eea;">推荐结果评比</h3>';
    
    // LLM4Rec 评估
    if (result.llm4rec) {
        const llm = result.llm4rec;
        html += '<div style="margin-bottom: 20px; padding: 15px; background: white; border-radius: 8px; border-left: 4px solid #667eea;">';
        html += '<h4 style="margin-bottom: 10px; color: #667eea;">LLM4Rec 推荐</h4>';
        html += `<div style="margin-bottom: 10px;"><strong>评分:</strong> <span style="font-size: 1.2em; color: #667eea;">${llm.score || 'N/A'}/10</span></div>`;
        html += `<div style="margin-bottom: 10px;"><strong>评估理由:</strong> ${llm.reason || '无'}</div>`;
        if (llm.strengths && llm.strengths.length > 0) {
            html += `<div style="margin-bottom: 10px;"><strong>优势:</strong> ${llm.strengths.join('、')}</div>`;
        }
        if (llm.weaknesses && llm.weaknesses.length > 0) {
            html += `<div><strong>不足:</strong> ${llm.weaknesses.join('、')}</div>`;
        }
        html += '</div>';
    }
    
    // RecBole 评估
    if (result.recbole) {
        const rec = result.recbole;
        html += '<div style="margin-bottom: 20px; padding: 15px; background: white; border-radius: 8px; border-left: 4px solid #764ba2;">';
        html += '<h4 style="margin-bottom: 10px; color: #764ba2;">序列模型推荐</h4>';
        html += `<div style="margin-bottom: 10px;"><strong>评分:</strong> <span style="font-size: 1.2em; color: #764ba2;">${rec.score || 'N/A'}/10</span></div>`;
        html += `<div style="margin-bottom: 10px;"><strong>评估理由:</strong> ${rec.reason || '无'}</div>`;
        if (rec.strengths && rec.strengths.length > 0) {
            html += `<div style="margin-bottom: 10px;"><strong>优势:</strong> ${rec.strengths.join('、')}</div>`;
        }
        if (rec.weaknesses && rec.weaknesses.length > 0) {
            html += `<div><strong>不足:</strong> ${rec.weaknesses.join('、')}</div>`;
        }
        html += '</div>';
    }
    
    // 总结
    if (result.summary) {
        html += `<div style="padding: 15px; background: #e8f4f8; border-radius: 8px; margin-top: 15px;">`;
        html += `<strong>总体评价:</strong> ${result.summary}`;
        html += '</div>';
    }
    
    // 获胜者
    if (result.winner) {
        const winnerText = result.winner === 'llm4rec' ? 'LLM4Rec' : 
                          result.winner === 'recbole' ? '序列模型' : '平局';
        const winnerColor = result.winner === 'llm4rec' ? '#667eea' : 
                          result.winner === 'recbole' ? '#764ba2' : '#666';
        html += `<div style="margin-top: 15px; padding: 15px; background: ${winnerColor}; color: white; border-radius: 8px; text-align: center; font-size: 1.1em; font-weight: bold;">`;
        html += `🏆 推荐: ${winnerText}`;
        html += '</div>';
    }
    
    html += '</div>';
    judgeDiv.innerHTML = html;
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

async function loadSampleSequences() {
    // 确保sequence标签页是激活的
    const sequenceTab = document.getElementById('sequence-tab');
    if (!sequenceTab) {
        return;
    }
    
    // 如果标签页未激活，先激活它
    if (!sequenceTab.classList.contains('active')) {
        sequenceTab.classList.add('active');
        // 同时激活对应的按钮
        const tabBtn = document.querySelector('.tab-btn[data-tab="sequence"]');
        if (tabBtn) {
            document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            tabBtn.classList.add('active');
            sequenceTab.classList.add('active');
        }
    }
    
    const container = document.getElementById('sample-sequences-container');
    if (!container) {
        // 如果容器不存在，等待一下再试（最多重试3次）
        if (!window._sampleSequenceRetryCount) {
            window._sampleSequenceRetryCount = 0;
        }
        if (window._sampleSequenceRetryCount < 3) {
            window._sampleSequenceRetryCount++;
            setTimeout(() => {
                loadSampleSequences();
            }, 300);
            return;
        } else {
            return;
        }
    }
    
    // 重置重试计数
    window._sampleSequenceRetryCount = 0;
    
    container.innerHTML = '<div style="text-align: center; padding: 20px; color: #666;">正在加载示例序列...</div>';
    
    try {
        const data = await getSampleSequences(4);
        sampleSequences = data.sequences || [];
        
        if (sampleSequences.length === 0) {
            container.innerHTML = '<div style="text-align: center; padding: 20px; color: #ff9800;">⚠️ 未获取到示例序列，请检查后端数据</div>';
            return;
        }
        
        renderSampleSequences();
    } catch (error) {
        const errorMsg = error.message || '未知错误';
        container.innerHTML = `<div style="text-align: center; padding: 20px; color: #ff4757;">
            ❌ 加载失败: ${errorMsg}<br>
            <button onclick="location.reload()" style="margin-top: 10px; padding: 8px 16px; background: #667eea; color: white; border: none; border-radius: 5px; cursor: pointer;">刷新页面</button>
        </div>`;
    }
}

function renderSampleSequences() {
    const container = document.getElementById('sample-sequences-container');
    if (!container) {
        return;
    }
    
    container.innerHTML = '';
    
    if (sampleSequences.length === 0) {
        container.innerHTML = '<div style="text-align: center; padding: 20px; color: #666;">暂无示例序列</div>';
        return;
    }
    
    let renderedCount = 0;
    sampleSequences.forEach((seq, index) => {
        if (!seq) {
            return;
        }
        if (!seq.items || !Array.isArray(seq.items)) {
            return;
        }
        
        const sequenceCard = document.createElement('div');
        sequenceCard.className = 'sample-sequence-card';
        sequenceCard.dataset.index = index;
        
        // 序列标题
        const header = document.createElement('div');
        header.className = 'sample-sequence-header';
        header.innerHTML = `
            <span class="sequence-number">序列 ${index + 1}</span>
            <span class="sequence-length">${seq.length} 个商品</span>
        `;
        
        // 商品预览（显示前4个）
        const itemsPreview = document.createElement('div');
        itemsPreview.className = 'sample-sequence-items';
        
        const displayItems = seq.items.slice(0, 4);
        displayItems.forEach((item, itemIndex) => {
            const itemPreview = document.createElement('div');
            itemPreview.className = 'sample-sequence-item';
            
            const img = document.createElement('img');
            img.src = item.image_url || 'https://via.placeholder.com/60?text=No+Image';
            img.alt = item.title;
            img.onerror = function() {
                this.src = 'https://via.placeholder.com/60?text=No+Image';
            };
            
            const title = document.createElement('div');
            title.className = 'sample-sequence-item-title';
            title.textContent = item.title || '未知商品';
            title.title = item.title || '未知商品';
            
            itemPreview.appendChild(img);
            itemPreview.appendChild(title);
            itemsPreview.appendChild(itemPreview);
        });
        
        if (seq.items.length > 4) {
            const moreIndicator = document.createElement('div');
            moreIndicator.className = 'sample-sequence-more';
            moreIndicator.textContent = `+${seq.items.length - 4} 更多`;
            itemsPreview.appendChild(moreIndicator);
        }
        
        // 点击加载提示
        const loadHint = document.createElement('div');
        loadHint.className = 'sample-sequence-hint';
        loadHint.textContent = '点击加载此序列';
        
        sequenceCard.appendChild(header);
        sequenceCard.appendChild(itemsPreview);
        sequenceCard.appendChild(loadHint);
        
        // 点击事件
        sequenceCard.addEventListener('click', () => {
            loadSequenceFromSample(index);
        });
        
        container.appendChild(sequenceCard);
        renderedCount++;
    });
    
    if (renderedCount === 0) {
        container.innerHTML = '<div style="text-align: center; padding: 20px; color: #ff9800;">⚠️ 序列数据格式有问题，无法渲染</div>';
    } else {
        // 强制触发重排，确保样式应用
        container.offsetHeight;
    }
}

function loadSequenceFromSample(index) {
    if (index < 0 || index >= sampleSequences.length) {
        return;
    }
    
    const sequence = sampleSequences[index];
    // 将序列中的商品设置为已选商品
    selectedItems = [...sequence.items];
    renderHistory();
    
    // 添加视觉反馈
    const card = document.querySelector(`.sample-sequence-card[data-index="${index}"]`);
    if (card) {
        card.classList.add('loaded');
        setTimeout(() => {
            card.classList.remove('loaded');
        }, 1000);
    }
}

