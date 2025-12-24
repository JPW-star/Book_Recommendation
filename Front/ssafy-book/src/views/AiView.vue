<template>
    <div class="ai-view">
        <h1 class="page-title">AI 도서 추천</h1>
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
.ai-view {
    padding: 20px;
    max-width: 1600px;
    margin: 0 auto;
}

.page-title {
    text-align: center;
    color: #2c3e50;
    font-size: 2rem;
    margin-bottom: 30px;
}

.content-wrapper {
    display: grid;
    grid-template-columns: 550px 1fr;
    gap: 30px;
    align-items: start;
    max-width: 1440px;
    margin: 0 auto;
}

.left-panel {
    position: sticky;
    top: 20px;
}

.right-panel {
    min-height: 500px;
    display: flex;
    align-items: center;
    justify-content: center;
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
    color: #3498db;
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
    color: #7f8c8d;
    font-size: 1.1rem;
    animation: pulse 2s ease-in-out infinite;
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
    color: #95a5a6;
}

.empty-icon {
    font-size: 5rem;
    margin-bottom: 20px;
    opacity: 0.5;
}

.empty-state p {
    font-size: 1.2rem;
    line-height: 1.8;
    margin: 0;
}

@media (max-width: 1024px) {
    .content-wrapper {
        grid-template-columns: 1fr;
    }

    .left-panel {
        position: static;
    }

    .right-panel {
        min-height: 300px;
    }
}
</style>