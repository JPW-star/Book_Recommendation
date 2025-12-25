<template>
    <div class="thread">
        <div class="thread-header">
            <div class="header-icon">✍️</div>
            <h1 class="thread-title">thread</h1>
        </div>
        <div class="thread-stats" v-if="filteredThread.length > 0">
            <span class="stats-icon">📖</span>
            <p class="stats-text">총 {{ filteredThread.length }}개의 thread가 있습니다.</p>
        </div>
        <div class="thread-divider"></div>
        <div class="thread-content">
            <div v-if="filteredThread.length > 0" class="thread-list">
                <ThreadItem v-for="thread in filteredThread" :key="thread.id" :thread="thread" />
            </div>
            <div v-else class="empty-state">
                <div class="empty-icon">🌱</div>
                <p class="empty-text">작성된 thread가 없습니다.</p>
                <p class="empty-subtext">첫 번째 이야기를 들려주세요</p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread'
import { onMounted, computed } from 'vue'
import ThreadItem from '@/components/BookDetail/ThreadItem.vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getThreads()
})

defineProps({
    book: Object,
})

const filteredThread = computed(() => {
    return threadStore.threads.filter((thread) => {
        return thread.book.id === Number(route.params.id)
    })
})
</script>

<style scoped>
.thread {
    word-break: keep-all;
}

/* 헤더 섹션 */
.thread-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 20px;
}

.header-icon {
    font-size: 28px;
    filter: drop-shadow(0 2px 4px rgba(74, 124, 90, 0.3));
}

.thread-title {
    font-size: 24px;
    font-weight: 700;
    color: #1a2c21;
    margin: 0;
    font-family: 'Playfair Display', serif;
}

/* 통계 섹션 */
.thread-stats {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px 20px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.4) 0%, rgba(184, 209, 190, 0.4) 100%);
    border-radius: 12px;
    border: 1px solid rgba(106, 157, 120, 0.3);
    margin-bottom: 24px;
}

.stats-icon {
    font-size: 20px;
}

.stats-text {
    font-size: 15px;
    color: #3d6a4b;
    font-weight: 600;
    margin: 0;
}

/* 구분선 */
.thread-divider {
    height: 2px;
    background: linear-gradient(90deg, 
        transparent 0%, 
        rgba(106, 157, 120, 0.2) 20%, 
        rgba(106, 157, 120, 0.4) 50%, 
        rgba(106, 157, 120, 0.2) 80%, 
        transparent 100%);
    margin-bottom: 32px;
    border-radius: 1px;
}

/* 콘텐츠 */
.thread-content {
    position: relative;
}

.thread-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

/* 빈 상태 */
.empty-state {
    text-align: center;
    padding: 60px 20px;
    background: linear-gradient(135deg, rgba(248, 250, 248, 0.5) 0%, rgba(240, 245, 241, 0.5) 100%);
    border-radius: 16px;
    border: 2px dashed rgba(106, 157, 120, 0.3);
    position: relative;
    overflow: hidden;
}

.empty-state::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 30% 30%, rgba(220, 232, 223, 0.2) 0%, transparent 50%),
                radial-gradient(circle at 70% 70%, rgba(184, 209, 190, 0.2) 0%, transparent 50%);
    pointer-events: none;
}

.empty-icon {
    font-size: 48px;
    margin-bottom: 16px;
    filter: drop-shadow(0 2px 8px rgba(74, 124, 90, 0.2));
}

.empty-text {
    font-size: 18px;
    color: #3d6a4b;
    font-weight: 600;
    margin: 0 0 8px 0;
    position: relative;
    z-index: 1;
}

.empty-subtext {
    font-size: 14px;
    color: #6a9d78;
    font-weight: 500;
    margin: 0;
    font-style: italic;
    position: relative;
    z-index: 1;
}

/* 반응형 */
@media (max-width: 768px) {
    .thread-header {
        gap: 12px;
        margin-bottom: 16px;
    }
    
    .header-icon {
        font-size: 24px;
    }
    
    .thread-title {
        font-size: 20px;
    }
    
    .thread-stats {
        padding: 12px 16px;
        margin-bottom: 20px;
    }
    
    .stats-text {
        font-size: 14px;
    }
    
    .thread-divider {
        margin-bottom: 24px;
    }
    
    .thread-list {
        gap: 12px;
    }
    
    .empty-state {
        padding: 40px 16px;
    }
    
    .empty-icon {
        font-size: 36px;
        margin-bottom: 12px;
    }
    
    .empty-text {
        font-size: 16px;
    }
    
    .empty-subtext {
        font-size: 13px;
    }
}

@media (max-width: 480px) {
    .thread-header {
        gap: 10px;
        margin-bottom: 12px;
    }
    
    .thread-title {
        font-size: 18px;
    }
    
    .thread-stats {
        padding: 10px 12px;
        margin-bottom: 16px;
    }
    
    .thread-divider {
        margin-bottom: 20px;
    }
    
    .empty-state {
        padding: 32px 12px;
    }
    
    .empty-text {
        font-size: 15px;
    }
}
</style>