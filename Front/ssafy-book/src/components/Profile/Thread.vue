<template>
    <div class="thread-wrapper">
        <div v-if="selectedDate" class="thread-list-section">
            <div class="content-wrapper">
                <div class="section-header">
                    <h3>{{ selectedDate }} 작성한 스레드</h3>
                </div>
                <div v-if="filteredThreads.length > 0" class="thread-list">
                    <div v-for="thread in paginatedThreads" :key="thread.id" class="thread-item">
                        <RouterLink
                            :to="{ name: 'threadDetail', params: { threadId: thread.id, bookId: thread.book } }">
                            <div class="thread-info">
                                <h4>{{ thread.title }}</h4>
                                <p class="thread-content">{{ thread.content }}</p>
                            </div>
                            <div class="thread-meta">
                                <span class="thread-book" v-if="thread.book">{{ thread.book.title }}</span>
                            </div>
                        </RouterLink>
                    </div>
                </div>
                <div v-else class="no-threads">
                    해당 날짜에 작성한 스레드가 없습니다.
                </div>
            </div>

            <!-- Pagination -->
            <div v-if="totalPages > 1" class="pagination-controls">
                <button @click="prevPage" :disabled="currentPage === 1" class="page-btn">
                    &lt;
                </button>
                <span class="page-info">{{ currentPage }} / {{ totalPages }}</span>
                <button @click="nextPage" :disabled="currentPage === totalPages" class="page-btn">
                    &gt;
                </button>
            </div>
        </div>
        <div v-else class="thread-list-section empty-state">
            <p>날짜를 선택하여 작성한 스레드를 확인하세요.</p>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, defineProps, watch } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { RouterLink } from "vue-router";

const threadStore = useThreadStore();

const props = defineProps({
    selectedDate: String,
});

const currentPage = ref(1);
const itemsPerPage = 4;

onMounted(() => {
    threadStore.getMyThreads();
});

const filteredThreads = computed(() => {
    if (!props.selectedDate) return [];
    return threadStore.myThreads.filter(thread =>
        thread.created_at && thread.created_at.startsWith(props.selectedDate)
    );
});

const totalPages = computed(() => {
    return Math.ceil(filteredThreads.value.length / itemsPerPage);
});

const paginatedThreads = computed(() => {
    const start = (currentPage.value - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    return filteredThreads.value.slice(start, end);
});

const nextPage = () => {
    if (currentPage.value < totalPages.value) {
        currentPage.value++;
    }
};

const prevPage = () => {
    if (currentPage.value > 1) {
        currentPage.value--;
    }
};

// Reset page when date changes
watch(() => props.selectedDate, () => {
    currentPage.value = 1;
});
</script>

<style scoped>
.thread-wrapper {
    width: 100%;
    height: 100%;
    min-width: 0;
    /* Important for flex/grid children */
}

.thread-list-section {
    background: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 20px 60px rgba(47, 79, 58, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.8);
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-sizing: border-box;
    overflow: hidden;
}

.content-wrapper {
    flex: 1;
    overflow: hidden;
    display: flex;
    flex-direction: column;
}

.empty-state {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 400px;
    color: #8fb89a;
    font-size: 1.1rem;
    text-align: center;
}

.section-header {
    margin-bottom: 40px;
    padding-bottom: 15px;
    border-bottom: 3px solid transparent;
    background: linear-gradient(to right, #6a9d78 0%, #2f4f3a 100%) left bottom no-repeat;
    background-size: 100% 3px;
    width: fit-content;
    flex-shrink: 0;
}

.section-header h3 {
    font-size: 1.4rem;
    font-weight: 700;
    color: #1a2c21;
    margin: 0;
    padding-bottom: 5px;
    background: linear-gradient(135deg, #1a2c21 0%, #3d6a4b 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.thread-list {
    display: flex;
    flex-direction: column;
    gap: 15px;
    flex: 1;
    overflow-y: auto;
    padding-right: 5px;
}

/* Custom Scrollbar */
.thread-list::-webkit-scrollbar {
    width: 6px;
}

.thread-list::-webkit-scrollbar-track {
    background: transparent;
}

.thread-list::-webkit-scrollbar-thumb {
    background-color: rgba(106, 157, 120, 0.3);
    border-radius: 3px;
}

.thread-item {
    padding: 16px;
    border: 1px solid #dce8df;
    border-radius: 16px;
    transition: all 0.2s ease;
    background: white;
}

.thread-item:hover {
    border-color: #6a9d78;
    box-shadow: 0 8px 24px rgba(47, 79, 58, 0.1);
    transform: translateY(-2px);
}

.thread-item a {
    text-decoration: none;
    color: inherit;
    display: block;
}

.thread-item h4 {
    margin: 0 0 8px 0;
    color: #1a2c21;
    font-size: 1.1rem;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    word-break: break-all;
}

.thread-content {
    color: #5d7568;
    margin: 8px 0;
    line-height: 1.5;
    font-size: 0.9rem;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    word-break: break-all;
    overflow-wrap: break-word;
}

.thread-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid #e8f5eb;
    font-size: 0.85rem;
    min-width: 0;
}

.thread-book {
    color: #4a7c5a;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 100%;
}

.pagination-controls {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 20px;
    margin-top: 20px;
    flex-shrink: 0;
}

.page-btn {
    background: #f0f5f1;
    border: none;
    color: #2f4f3a;
    font-weight: bold;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    cursor: pointer;
    transition: all 0.2s ease;
    display: flex;
    align-items: center;
    justify-content: center;
}

.page-btn:hover:not(:disabled) {
    background: #dce8df;
    transform: scale(1.1);
}

.page-btn:disabled {
    opacity: 0.3;
    cursor: not-allowed;
}

.page-info {
    font-size: 0.9rem;
    font-weight: 600;
    color: #4a7c5a;
}

.no-threads {
    text-align: center;
    padding: 60px 20px;
    color: #8fb89a;
    font-size: 1.1rem;
}

@media (max-width: 768px) {
    .thread-list-section {
        padding: 20px;
    }

    .section-header h3 {
        font-size: 1.2rem;
    }
}
</style>