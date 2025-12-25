<template>
    <div class="thread-wrapper">
        <div class="container">
            <div class="header">
                <h2>Thread</h2>
                <p>독서의 순간을 함께 나눠요.</p>
            </div>

            <div class="thread-list" v-if="threadStore.topThreads.length > 0">
                <ThreadItem v-for="thread in threadStore.topThreads.slice(0, 4)" :key="thread.id" :thread="thread" />
            </div>

            <div class="empty-state" v-else>
                <div class="empty-icon">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                        <polyline points="14,2 14,8 20,8"/>
                        <line x1="16" y1="13" x2="8" y2="13"/>
                        <line x1="16" y1="17" x2="8" y2="17"/>
                        <polyline points="10,9 9,9 8,9"/>
                    </svg>
                </div>
                <p>작성된 thread가 없습니다.</p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread';
import ThreadItem from '@/components/Main/Thread/ThreadItem.vue';
import { onMounted } from 'vue';

const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getTopThreads()
})


</script>

<style scoped>
/* Thread 섹션 - 정원 테마 */
.thread-wrapper {
    background: linear-gradient(135deg, #f9f6ef 0%, #f0f5f1 100%);
    padding: 80px 0;
    position: relative;
}

.thread-wrapper::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="15" cy="35" r="1.2" fill="%23dce8df" opacity="0.4"/><circle cx="85" cy="15" r="0.8" fill="%23b8d1be" opacity="0.6"/><circle cx="60" cy="85" r="1.5" fill="%236a9d78" opacity="0.3"/><circle cx="25" cy="75" r="1" fill="%238fb89a" opacity="0.5"/></svg>') repeat;
    pointer-events: none;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
    position: relative;
    z-index: 2;
}

.header {
    text-align: center;
    margin-bottom: 48px;
}

.header h2 {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: #1a2c21;
    margin: 0 0 16px;
}

.header p {
    font-size: 1.1rem;
    color: #3d6a4b;
    margin: 0;
    opacity: 0.9;
}

.thread-list {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 24px;
    min-height: 380px;
}

/* Empty State */
.empty-state {
    text-align: center;
    padding: 60px 20px;
    background: rgba(255, 255, 255, 0.8);
    border-radius: 20px;
    backdrop-filter: blur(10px);
    border: 1px solid rgba(220, 232, 223, 0.3);
    max-width: 400px;
    margin: 0 auto;
}

.empty-icon {
    width: 80px;
    height: 80px;
    margin: 0 auto 20px;
    background: rgba(74, 124, 90, 0.1);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.empty-icon svg {
    width: 32px;
    height: 32px;
    color: #4a7c5a;
}

.empty-state p {
    font-size: 16px;
    color: #3d6a4b;
    margin: 0;
    opacity: 0.8;
}

/* 반응형 디자인 */
@media (max-width: 1200px) {
    .thread-list {
        grid-template-columns: repeat(3, 1fr);
        gap: 20px;
    }
}

@media (max-width: 960px) {
    .thread-wrapper {
        padding: 60px 0;
    }
    
    .container {
        padding: 0 20px;
    }
    
    .thread-list {
        grid-template-columns: repeat(2, 1fr);
        min-height: 0;
    }
    
    .header h2 {
        font-size: 2rem;
    }
    
    .empty-state {
        padding: 40px 20px;
    }
    
    .empty-icon {
        width: 60px;
        height: 60px;
    }
    
    .empty-icon svg {
        width: 24px;
        height: 24px;
    }
}

@media (max-width: 600px) {
    .thread-list {
        grid-template-columns: 1fr;
    }
}
</style>