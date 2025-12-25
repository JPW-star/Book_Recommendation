<template>
    <div class="ai-view">
        <div class="content-wrapper">
            <div class="left-panel">
                <Prompt />
            </div>
            <div class="right-panel">
                <div v-if="AIstore.isLoading" class="loading-container">
                    <div class="loading-content">
                        <div class="wave">
                            <span>검</span>
                            <span>색</span>
                            <span>중</span>
                            <span>.</span>
                            <span>.</span>
                            <span>.</span>
                        </div>
                        <div class="loading-subtext">AI가 최적의 책을 찾고 있습니다</div>
                    </div>
                </div>
                <div v-else-if="AIstore.aiResponse && AIstore.aiResponse.length > 0" class="result-wrapper">
                    <Result />
                </div>
                <div v-else class="empty-state">
                    <div class="empty-icon">📚</div>
                    <p>왼쪽에서 조건을 선택하고<br />추천 받기를 눌러주세요</p>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { onMounted } from 'vue';
import Prompt from '@/components/ai/Prompt.vue';
import Result from '@/components/ai/Result.vue';
import { useAIstore } from '@/stores/ai';
import { onBeforeRouteLeave } from 'vue-router';

const AIstore = useAIstore();

onMounted(() => {
    AIstore.resetResults();
});


</script>

<style scoped>
:root {
    --garden-primary: #4a7c5a;
    --garden-secondary: #6a9d78;
    --garden-light: #8fb89a;
    --garden-soft: #dce8df;
    --garden-text: #1a2c21;
    --garden-text-light: #3d6a4b;
}

.ai-view {
    min-height: 100vh;
    background: linear-gradient(135deg, #f4f7f5 0%, #e8f5eb 50%, #dce8df 100%);
    padding: 112px 20px 80px;
    position: relative;
    word-break: keep-all;
}

.ai-view::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 30% 70%, rgba(106, 157, 120, 0.08) 0%, transparent 50%),
                radial-gradient(circle at 70% 30%, rgba(143, 184, 154, 0.08) 0%, transparent 50%);
    pointer-events: none;
}

.page-title {
    text-align: center;
    color: var(--garden-text);
    font-size: 2.5rem;
    font-weight: 700;
    font-family: 'Playfair Display', serif;
    letter-spacing: -0.5px;
    text-shadow: 0 2px 4px rgba(26, 44, 33, 0.1);
    margin-bottom: 40px;
    position: relative;
    z-index: 1;
}

.content-wrapper {
    display: grid;
    grid-template-columns: 550px 1fr;
    gap: 40px;
    align-items: start;
    max-width: 1440px;
    margin: 0 auto;
    position: relative;
    z-index: 1;
}

.left-panel {
    position: sticky;
    top: 132px;
}

.right-panel {
    min-height: 500px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.8);
    border-radius: 20px;
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(10px);
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.08);
}

.loading-container {
    width: 100%;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 60px 20px;
}

.loading-content {
    text-align: center;
}

.wave {
    display: flex;
    justify-content: center;
    gap: 4px;
    font-size: 2.5rem;
    font-weight: bold;
    color: var(--garden-primary);
    margin-bottom: 20px;
}

.wave span {
    display: inline-block;
    animation: wave 1.5s ease-in-out infinite;
}

.wave span:nth-child(1) {
    animation-delay: 0s;
}

.wave span:nth-child(2) {
    animation-delay: 0.1s;
}

.wave span:nth-child(3) {
    animation-delay: 0.2s;
}

.wave span:nth-child(4) {
    animation-delay: 0.3s;
}

.wave span:nth-child(5) {
    animation-delay: 0.4s;
}

.wave span:nth-child(6) {
    animation-delay: 0.5s;
}

@keyframes wave {

    0%,
    60%,
    100% {
        transform: translateY(0);
    }

    30% {
        transform: translateY(-20px);
    }
}

.loading-subtext {
    color: var(--garden-text-light);
    font-size: 1.1rem;
    animation: pulse 2s ease-in-out infinite;
    opacity: 0.8;
}

@keyframes pulse {

    0%,
    100% {
        opacity: 0.6;
    }

    50% {
        opacity: 1;
    }
}

.result-wrapper {
    width: 100%;
    animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(20px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.empty-state {
    text-align: center;
    padding: 80px 20px;
    color: var(--garden-text-light);
    opacity: 0.7;
}

.empty-icon {
    font-size: 5rem;
    margin-bottom: 20px;
    opacity: 0.5;
    filter: drop-shadow(0 4px 8px rgba(74, 124, 90, 0.2));
}

.empty-state p {
    font-size: 1.2rem;
    line-height: 1.8;
    margin: 0;
}

@media (max-width: 1024px) {
    .ai-view {
        padding: 88px 16px 60px;
    }
    
    .content-wrapper {
        grid-template-columns: 1fr;
        gap: 32px;
    }

    .left-panel {
        position: static;
    }

    .right-panel {
        min-height: 300px;
    }
    
    .page-title {
        font-size: 2rem;
        margin-bottom: 32px;
    }
}

@media (max-width: 768px) {
    .ai-view {
        padding: 80px 12px 40px;
    }
    
    .content-wrapper {
        gap: 24px;
    }
    
    .page-title {
        font-size: 1.8rem;
        margin-bottom: 24px;
    }
    
    .right-panel {
        border-radius: 16px;
        min-height: 250px;
    }
    
    .empty-state {
        padding: 60px 16px;
    }
    
    .empty-icon {
        font-size: 4rem;
    }
    
    .empty-state p {
        font-size: 1rem;
    }
    
    .wave {
        font-size: 2rem;
    }
    
    .loading-subtext {
        font-size: 1rem;
    }
}
</style>