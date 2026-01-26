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
    console.log('[Main] DOMContentLoaded 事件触发');
    console.log('[Main] 开始初始化各个模块...');
    try {
        initTabs();
        console.log('[Main] Tabs 初始化完成');
        initSequence();
        console.log('[Main] Sequence 初始化完成');
        initDialogueTab();
        console.log('[Main] Dialogue 初始化完成');
        initCategoryTab();
        console.log('[Main] Category 初始化完成');
    } catch (error) {
        console.error('[Main] 初始化过程中出错:', error);
        console.error('[Main] 错误堆栈:', error.stack);
    }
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

