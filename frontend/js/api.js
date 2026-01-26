/**
 * API调用封装
 */
const API_BASE = '';

async function apiCall(endpoint, options = {}) {
    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
    });
    
    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: response.statusText }));
        throw new Error(error.detail || '请求失败');
    }
    
    return response.json();
}

// 商品相关API
export async function getRandomItems(count = 16) {
    return apiCall(`/api/items/random?count=${count}`);
}

export async function getItem(parent_asin) {
    return apiCall(`/api/items/${parent_asin}`);
}

// 序列推荐API
export async function recommendSequence(history, topk = 5) {
    return apiCall('/api/sequence/recommend', {
        method: 'POST',
        body: JSON.stringify({ history, topk }),
    });
}

export async function recommendWithReason(history) {
    return apiCall('/api/sequence/reason', {
        method: 'POST',
        body: JSON.stringify({ history }),
    });
}

export async function getSampleSequences(count = 10) {
    return apiCall(`/api/sequence/samples?count=${count}`);
}

export async function judgeRecommendations(history, llm4recItem, recboleItem) {
    return apiCall('/api/sequence/judge', {
        method: 'POST',
        body: JSON.stringify({
            history: history,
            llm4rec_item: llm4recItem,
            recbole_item: recboleItem
        }),
    });
}

// 对话式推荐API
export async function initDialogue(history) {
    return apiCall('/api/dialogue/init', {
        method: 'POST',
        body: JSON.stringify({ history, use_template: true }),
    });
}

export async function sendDialogueMessage(messages, newMessage = null) {
    return apiCall('/api/dialogue/message', {
        method: 'POST',
        body: JSON.stringify({ 
            messages: messages.map(m => ({ role: m.role, content: m.content })),
            new_message: newMessage 
        }),
    });
}

export async function normalizeDialogueInput(userInput, selectedItems = null, inputType = 'history') {
    return apiCall('/api/dialogue/normalize', {
        method: 'POST',
        body: JSON.stringify({ user_input: userInput, selected_items: selectedItems, input_type: inputType }),
    });
}

// 基于兴趣的推荐API
export async function getCategoryTypes() {
    return apiCall('/api/category/types');
}

export async function queryCategory(messages, newMessage = null, category = null) {
    return apiCall('/api/category/query', {
        method: 'POST',
        body: JSON.stringify({ 
            messages: messages.map(m => ({ role: m.role, content: m.content })),
            new_message: newMessage,
            category 
        }),
    });
}

export async function normalizeCategoryInput(userInput, inputType = 'query') {
    return apiCall('/api/category/normalize', {
        method: 'POST',
        body: JSON.stringify({ user_input: userInput, input_type: inputType }),
    });
}

