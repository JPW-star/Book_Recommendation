<template>
    <div class="thread-detail-container">
        <div class="content-wrapper">
            <!-- 사이드바 -->
            <aside class="sidebar">
                <div class="sidebar-section profile-section">
                    <div class="section-header">
                        <span class="section-icon">👤</span>
                        <h3 class="section-title">작성자 정보</h3>
                    </div>
                    <div class="sidebar-card">
                        <Profile :thread="thread" />
                    </div>
                </div>
                
                <div class="sidebar-section book-section">
                    <div class="section-header">
                        <span class="section-icon">📚</span>
                        <h3 class="section-title">도서 정보</h3>
                    </div>
                    <div class="sidebar-card">
                        <Book :book="book" />
                    </div>
                </div>
            </aside>
            
            <!-- 메인 콘텐츠 -->
            <main class="main-content">
                <article class="thread-article">
                    <Thread :thread="thread" />
                </article>
                
                <section class="comment-section">
                    <Comment :thread="thread" :book="book" />
                </section>
            </main>
        </div>
    </div>
</template>

<script setup>
import Comment from '@/components/ThreadDetail/Comment/Comment.vue';
import Profile from '@/components/ThreadDetail/Profile.vue';
import Book from '@/components/ThreadDetail/Book.vue';
import Thread from '@/components/ThreadDetail/Thread.vue';

import { onMounted, computed } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useBookStore } from '@/stores/book';
import { useRoute } from 'vue-router';

const route = useRoute()
const threadStore = useThreadStore()
const bookStore = useBookStore()

onMounted(() => {
    // bookStore.getBooks()
    threadStore.getThreads()
})

const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.id === Number(route.params.bookId)
    })
})

const thread = computed(() => {
    return threadStore.threads.find((thread) => {
        return thread.id === Number(route.params.threadId)
    })
})

</script>

<style scoped>
.thread-detail-container {
    background: linear-gradient(135deg, #f4f7f5 0%, #e8f5eb 50%, #dce8df 100%);
    min-height: 100vh;
    padding: 112px 0 80px;
    position: relative;
    word-break: keep-all;
}

.thread-detail-container::before {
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
    padding: 0 20px;
    display: grid;
    grid-template-columns: 300px 1fr;
    gap: 32px;
    align-items: start;
    position: relative;
    z-index: 2;
}

/* 사이드바 스타일 */
.sidebar {
    display: flex;
    flex-direction: column;
    gap: 24px;
    position: sticky;
    top: 140px;
}

.sidebar-section {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 8px 24px rgba(74, 124, 90, 0.08);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(10px);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.sidebar-section:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 32px rgba(74, 124, 90, 0.12);
}

.section-header {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    padding: 16px 20px;
    display: flex;
    align-items: center;
    gap: 12px;
    position: relative;
    overflow: hidden;
}

.section-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(45deg, transparent 0%, rgba(255, 255, 255, 0.1) 50%, transparent 100%);
    animation: shimmer 3s ease-in-out infinite;
}

@keyframes shimmer {
    0%, 100% { transform: translateX(-100%); }
    50% { transform: translateX(100%); }
}

.section-icon {
    font-size: 18px;
    z-index: 2;
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}

.section-title {
    font-size: 16px;
    font-weight: 700;
    color: white;
    margin: 0;
    font-family: 'Playfair Display', serif;
    z-index: 2;
    text-shadow: 0 2px 4px rgba(0,0,0,0.2);
}

.sidebar-card {
    padding: 20px;
    position: relative;
}

/* 메인 콘텐츠 */
.main-content {
    display: flex;
    flex-direction: column;
    gap: 24px;
    min-width: 0;
}

/* 쓰레드 아티클 */
.thread-article {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.1);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(12px);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    position: relative;
}

.thread-article:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 50px rgba(74, 124, 90, 0.15);
}

.article-header {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    padding: 20px 24px;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
}

.article-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(45deg, transparent 0%, rgba(255, 255, 255, 0.1) 50%, transparent 100%);
    animation: shimmer 4s ease-in-out infinite;
}

.article-icon {
    font-size: 24px;
    z-index: 2;
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}

.article-decoration {
    width: 60px;
    height: 3px;
    background: linear-gradient(90deg, rgba(255,255,255,0.3) 0%, rgba(255,255,255,0.8) 50%, rgba(255,255,255,0.3) 100%);
    border-radius: 2px;
    z-index: 2;
}

/* 댓글 섹션 */
.comment-section {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    padding: 0 32px 32px;
    overflow: hidden;
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.1);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(12px);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    position: relative;
}

.comment-section:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 50px rgba(74, 124, 90, 0.15);
}

.comment-header {
    background: linear-gradient(135deg, #6a9d78 0%, #5a8c6a 100%);
    padding: 20px 24px;
    display: flex;
    align-items: center;
    gap: 12px;
    position: relative;
}

.comment-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(45deg, transparent 0%, rgba(255, 255, 255, 0.1) 50%, transparent 100%);
    animation: shimmer 5s ease-in-out infinite;
}

.comment-icon {
    font-size: 20px;
    z-index: 2;
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}

.comment-title {
    font-size: 18px;
    font-weight: 700;
    color: white;
    margin: 0;
    font-family: 'Playfair Display', serif;
    z-index: 2;
    text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    flex: 1;
}

.comment-decoration {
    width: 50px;
    height: 2px;
    background: linear-gradient(90deg, rgba(255,255,255,0.3) 0%, rgba(255,255,255,0.8) 50%, rgba(255,255,255,0.3) 100%);
    border-radius: 1px;
    z-index: 2;
}

/* 반응형 디자인 */
@media (max-width: 1024px) {
    .thread-detail-container {
        padding: 100px 0 60px;
    }
    
    .content-wrapper {
        grid-template-columns: 1fr;
        padding: 0 16px;
        gap: 24px;
    }
    
    .sidebar {
        position: static;
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 16px;
    }
    
    .sidebar-section {
        border-radius: 16px;
    }
    
    .section-header {
        padding: 12px 16px;
    }
    
    .sidebar-card {
        padding: 16px;
    }
}

@media (max-width: 768px) {
    .thread-detail-container {
        padding: 92px 0 50px;
    }
    
    .content-wrapper {
        padding: 0 12px;
        gap: 20px;
    }
    
    .sidebar {
        grid-template-columns: 1fr;
        gap: 16px;
    }
    
    .thread-article,
    .comment-section {
        border-radius: 16px;
    }
    
    .comment-section {
        padding: 24px;
    }
    
    .article-header,
    .comment-header {
        padding: 16px 20px;
    }
    
    .section-title {
        font-size: 14px;
    }
    
    .comment-title {
        font-size: 16px;
    }
}

@media (max-width: 480px) {
    .thread-detail-container {
        padding: 88px 0 40px;
    }
    
    .content-wrapper {
        padding: 0 8px;
        gap: 16px;
    }
    
    .section-header {
        padding: 10px 12px;
        gap: 8px;
    }
    
    .article-header {
        padding: 12px 16px;
        gap: 12px;
    }
    
    .comment-header {
        padding: 12px 16px;
        gap: 10px;
    }
    
    .comment-section {
        padding: 20px;
    }
    
    .sidebar-card {
        padding: 12px;
    }
    
    .section-title {
        font-size: 13px;
    }
    
    .comment-title {
        font-size: 15px;
    }
    
    .article-decoration,
    .comment-decoration {
        width: 40px;
        height: 2px;
    }
}
</style>