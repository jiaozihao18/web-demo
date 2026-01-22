/**
 * 主逻辑 - 页面切换和初始化
 */
import { initSequence } from './sequence.js';
import { initDialogueTab } from './dialogue.js';
import { initCategoryTab } from './category.js';

// 导出给全局使用
window.initSequence = initSequence;
window.initDialogueTab = initDialogueTab;
window.initCategoryTab = initCategoryTab;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    initTabs();
    initSequence();
    initDialogueTab();
    initCategoryTab();
});

function initTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetTab = button.dataset.tab;
            
            // 移除所有active类
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // 添加active类
            button.classList.add('active');
            document.getElementById(`${targetTab}-tab`).classList.add('active');
        });
    });
}

