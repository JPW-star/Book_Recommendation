<template>
    <div class="book-detail-container">
        <div class="content-wrapper">
            <!-- 상단 책 정보 -->
            <header class="book-header">
                <Book :book="book" />
            </header>

            <!-- 하단 콘텐츠 -->

            <!-- 오른쪽 메인 콘텐츠 -->
            <main class="main-content">
                <section class="description-section">
                    <BookDescription :book="book" />
                </section>
                <section class="thread-section">
                    <ThreadList />
                </section>
            </main>
        </div>
    </div>
</template>

<script setup>
import Book from '@/components/BookDetail/Book.vue';
import BookDescription from '@/components/BookDetail/BookDescription.vue';
import ThreadList from '@/components/BookDetail/ThreadList.vue';

import { useRoute } from 'vue-router';
import axios from 'axios';
import { onMounted, ref } from 'vue';

const route = useRoute()
const bookId = Number(route.params.id)
const book = ref(null)

onMounted(() => {
    axios({
        menthod: 'get',
        url: `http://127.0.0.1:8000/api/v1/books/${bookId}/`,
    }).then((res) => {
        book.value = res.data
    }).catch(err => console.log(err.response.data))
})

</script>

<style scoped>
.book-detail-container {
    background: linear-gradient(135deg, #f4f7f5 0%, #e8f5eb 50%, #dce8df 100%);
    min-height: 100vh;
    padding: 112px 0 80px; /* 헤더 높이 72px + 상단 여백 40px */
    position: relative;
}

.book-detail-container::before {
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

.content-wrapper {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 40px;
    display: flex;
    flex-direction: column;
    gap: 32px;
    position: relative;
}

/* 책 헤더 */
.book-header {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    padding: 32px;
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.1);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(12px);
    position: relative;
    overflow: hidden;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    word-break: keep-all;
}

.book-header:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 50px rgba(74, 124, 90, 0.15);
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
    gap: 24px;
}

.description-section,
.thread-section {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    padding: 32px;
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.1);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(12px);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    position: relative;
    overflow: hidden;
    word-break: keep-all;
}

.description-section::before {
    content: '🌿';
    position: absolute;
    top: 24px;
    right: 24px;
    font-size: 24px;
    opacity: 0.6;
}

.thread-section {
    position: relative;
}

.thread-section::before {
    content: '💬';
    position: absolute;
    top: 24px;
    right: 24px;
    font-size: 24px;
    opacity: 0.6;
}

.description-section:hover,
.thread-section:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 50px rgba(74, 124, 90, 0.15);
}

/* 반응형 */
@media (max-width: 1024px) {
    .content-wrapper {
        padding: 0 24px;
        gap: 24px;
    }
    
    .book-header,
    .description-section,
    .thread-section {
        padding: 24px;
    }
}

@media (max-width: 768px) {
    .book-detail-container {
        padding: 92px 0 60px; /* 모바일에서 줄인 패딩 */
    }
    
    .content-wrapper {
        padding: 0 20px;
        gap: 20px;
    }
    
    .book-header,
    .description-section,
    .thread-section {
        padding: 20px;
        border-radius: 16px;
    }
    
    .description-section::before,
    .thread-section::before {
        top: 16px;
        right: 16px;
        font-size: 20px;
    }
}

/* 비사용 스타일 제거 */
.content-grid,
.sidebar,
.sidebar-card,
.music-section,
.music-btn {
    display: none;
}
</style>