<template>
    <div class="static-container">
        <div v-if="selectedDate" class="thread-list-section">
            <div class="section-header">
                <h3>{{ selectedDate }} 작성한 스레드</h3>
            </div>
            <div v-if="filteredThreads.length > 0" class="thread-list">
                <div v-for="thread in filteredThreads" :key="thread.id" class="thread-item">
                    <RouterLink :to="{ name: 'threadDetail', params: { threadId: thread.id, bookId: thread.book } }">
                        <h4>{{ thread.title }}</h4>
                        <p class="thread-content">{{ thread.content }}</p>
                        <div class="thread-meta">
                            <span class="thread-book" v-if="thread.book">📚 {{ thread.book.title }}</span>
                        </div>
                    </RouterLink>
                </div>
            </div>
            <div v-else class="no-threads">
                해당 날짜에 작성한 스레드가 없습니다.
            </div>
        </div>
        <div v-else class="thread-list-section">여기에 스레드 목록이 보여집니다.</div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, defineProps } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { RouterLink } from "vue-router";


const threadStore = useThreadStore();

const { selectedDate } = defineProps({
    selectedDate: String,
});

onMounted(() => {
    threadStore.getMyThreads();
});

const filteredThreads = computed(() => {
    if (!selectedDate) return [];
    return threadStore.myThreads.filter(thread =>
        thread.created_at && thread.created_at.startsWith(selectedDate)
    );
});
</script>

<style scoped>
.static-container {
    width: 100%;
}

.section-header {
    margin-bottom: 30px;
    padding-bottom: 20px;
    border-bottom: 3px solid transparent;
    background: linear-gradient(to right, #667eea 0%, #764ba2 100%) left bottom no-repeat;
    background-size: 150px 3px;
}

.section-header h3 {
    font-size: 1.6rem;
    font-weight: 700;
    color: #1a1a1a;
    margin: 0;
    padding-bottom: 5px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.thread-list-section {
    background: white;
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.thread-list {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.thread-item {
    padding: 20px;
    border: 2px solid #f0f0f0;
    border-radius: 16px;
    transition: all 0.3s ease;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
}

.thread-item:hover {
    border-color: #667eea;
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.15);
    transform: translateY(-2px);
}

.thread-item a {
    text-decoration: none;
    color: inherit;
    display: block;
}

.thread-item h4 {
    margin: 0 0 12px 0;
    color: #1a1a1a;
    font-size: 1.2rem;
    font-weight: 600;
}

.thread-content {
    color: #555;
    margin: 12px 0;
    line-height: 1.7;
    font-size: 0.95rem;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.thread-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 15px;
    padding-top: 15px;
    border-top: 1px solid #e9ecef;
    font-size: 0.9rem;
}

.thread-book {
    color: #667eea;
    font-weight: 600;
}

.no-threads {
    text-align: center;
    padding: 60px 20px;
    color: #aaa;
    font-size: 1.1rem;
}

@media (max-width: 768px) {
    .thread-list-section {
        padding: 20px;
    }

    .thread-item {
        padding: 16px;
    }

    .section-header h3 {
        font-size: 1.3rem;
    }
}
</style>