<template>
    <div class="book-detail-container">
        <div class="content-wrapper">
            <!-- 상단 책 정보 -->
            <header class="book-header">
                <Book :book="book" />
            </header>

            <!-- 하단 콘텐츠 -->
            <div class="content-grid">
                <!-- 왼쪽 사이드바 -->
                <aside class="sidebar">
                    <div class="sidebar-card">
                        <Author />
                    </div>
                    <div class="sidebar-card music-section">
                        <button class="music-btn">🎵 음악 추천</button>
                    </div>
                </aside>

                <!-- 오른쪽 메인 콘텐츠 -->
                <main class="main-content">
                    <section class="description-section">
                        <BookDescription />
                    </section>
                    <section class="thread-section">
                        <ThreadList />
                    </section>
                </main>
            </div>
        </div>
    </div>
</template>

<script setup>
import Author from '@/components/BookDetail/Author.vue';
import Book from '@/components/BookDetail/Book.vue';
import BookDescription from '@/components/BookDetail/BookDescription.vue';
import ThreadList from '@/components/BookDetail/ThreadList.vue';

import { useRoute } from 'vue-router';
import { useBookStore } from '@/stores/book';
import { onMounted, computed } from 'vue';

const route = useRoute()
const bookStore = useBookStore()

onMounted(() => {
    bookStore.getBooks()
})

const book = computed(() => {
    const bookId = Number(route.params.id)
    return bookStore.books.find((book) => {
        return book.id === bookId
    })
})

</script>

<style scoped>
.book-detail-container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    background-color: #fafafa;
    min-height: 100vh;
}

.content-wrapper {
    display: flex;
    flex-direction: column;
    gap: 2rem;
}

/* 책 헤더 */
.book-header {
    background: white;
    border-radius: 8px;
    padding: 2rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    border-top: 4px solid #43a047;
}

/* 콘텐츠 그리드 */
.content-grid {
    display: grid;
    grid-template-columns: 280px 1fr;
    gap: 2rem;
    align-items: start;
}

/* 사이드바 */
.sidebar {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
}

.sidebar-card {
    background: white;
    border-radius: 8px;
    padding: 1.5rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    border: 1px solid #e0e0e0;
}

.music-section {
    display: flex;
    justify-content: center;
    align-items: center;
}

.music-btn {
    width: 100%;
    padding: 0.8rem 1.5rem;
    background-color: #43a047;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 1rem;
    font-weight: 500;
    transition: background-color 0.2s;
}

.music-btn:hover {
    background-color: #2e7d32;
}

/* 메인 콘텐츠 */
.main-content {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
}

.description-section,
.thread-section {
    background: white;
    border-radius: 8px;
    padding: 2rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.thread-section {
    border-left: 4px solid #43a047;
}

/* 반응형 */
@media (max-width: 1024px) {
    .content-grid {
        grid-template-columns: 1fr;
    }

    .sidebar {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 1rem;
    }
}

@media (max-width: 768px) {
    .book-detail-container {
        padding: 1rem;
    }

    .sidebar {
        grid-template-columns: 1fr;
    }
}
</style>