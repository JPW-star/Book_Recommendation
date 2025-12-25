<template>
    <div class="book-detail" v-if="book">
        <div class="book-cover">
            <img :src="props.book.cover" alt="도서 이미지">
            <div class="book-overlay"></div>
        </div>
        <div class="book-info">
            <p class="subtitle">{{ props.book.subTitle }}</p>
            <h2 class="title">{{ props.book.title }}</h2>
            <p class="author">🎨 {{ props.book.author }}</p>

            <div class="rating-section">
                <div class="stars">
                    <div class="stars-bg">★★★★★</div>
                    <div class="stars-fill" :style="{ width: starWidth }">★★★★★</div>
                </div>
                <span class="rating-text">{{ props.book.customerReviewRank }} / 10</span>
            </div>

            <div class="meta-info">
                <div class="meta-item">
                    <span class="meta-label">🔖 카테고리</span>
                    <span class="meta-value">{{ props.book.category.name }}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">🏢 출판사</span>
                    <span class="meta-value">{{ props.book.publisher }}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">📅 출판일</span>
                    <span class="meta-value">{{ props.book.pubdate }}</span>
                </div>
                <div class="meta-item isbn-item">
                    <span class="meta-label">📖 ISBN</span>
                    <span class="meta-value">{{ props.book.isbn13 }}</span>
                    <button class="copy-btn" @click="copyISBN" title="ISBN 복사">
                        <span class="copy-icon">📋</span>
                    </button>                    <!-- 토스트 메시지 -->
                    <div v-if="showToast" class="toast-message">
                        <span class="toast-icon">✅</span>
                        <span class="toast-text">복사 완료!</span>
                    </div>                </div>
            </div>
            
            <div class="action-section">
                <button class="like-btn" @click="likeBooks(props.book)" :class="{ 'liked': props.book.is_liked }">
                    <span class="like-icon">{{ props.book.is_liked ? '💚' : '🤍' }}</span>
                    <span>{{ props.book.is_liked ? '좋아요 취소' : '좋아요' }}</span>
                </button>
                <RouterLink :to="{ name: 'threadCreate', params: { bookId: props.book.id } }" class="thread-btn">
                    <span class="thread-icon">✍️</span>
                    <span>thread 작성</span>
                </RouterLink>
            </div>
        </div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread'
import { useBookStore } from '@/stores/book'
import { onMounted, computed, ref } from 'vue'
import { useUserStore } from '@/stores/user';

const userStore = useUserStore()

const likeBooks = function (book) {
    userStore.likeBooks(book)
}

const threadStore = useThreadStore()
const bookStore = useBookStore()

// 토스트 상태
const showToast = ref(false)

onMounted(() => {
    threadStore.getThreads()
    // bookStore.getBooks()
})

const props = defineProps({
    book: Object,
})

// 별점 너비 계산
const starWidth = computed(() => {
    const rating = props.book?.customerReviewRank || 0
    return `${(rating / 10) * 100}%`
})

// ISBN 복사 기능
const copyISBN = async () => {
    try {
        await navigator.clipboard.writeText(props.book.isbn13)
        // 토스트 메시지 표시
        showToast.value = true
        setTimeout(() => {
            showToast.value = false
        }, 2000) // 2초 후 사라짐
    } catch (err) {
        console.error('ISBN 복사에 실패했습니다:', err)
    }
}

</script>

<style scoped>
.book-detail {
    display: grid;
    grid-template-columns: 280px 1fr;
    gap: 40px;
    align-items: center;
}

/* 책 커버 */
.book-cover {
    position: relative;
    width: 100%;
    max-width: 300px;
    overflow: hidden;
    border-radius: 16px;
    box-shadow: 0 12px 32px rgba(74, 124, 90, 0.15);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.book-cover:hover {
    transform: translateY(-4px) scale(1.02);
    box-shadow: 0 16px 40px rgba(74, 124, 90, 0.2);
}

.book-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.4s ease;
}

.book-cover:hover img {
    transform: scale(1.05);
}

.book-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(45deg,
            transparent 0%,
            rgba(220, 232, 223, 0.1) 100%);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.book-cover:hover .book-overlay {
    opacity: 1;
}

/* 책 정보 */
.book-info {
    display: flex;
    flex-direction: column;
    gap: 20px;
    word-break: keep-all;
}

.subtitle {
    font-size: 14px;
    color: #6a9d78;
    font-weight: 500;
    margin: 0;
    opacity: 0.9;
    font-style: italic;
}

.title {
    font-size: 24px;
    font-weight: 700;
    color: #1a2c21;
    margin: 0;
    line-height: 1.3;
    font-family: 'Playfair Display', serif;
}

.author {
    font-size: 18px;
    color: #3d6a4b;
    font-weight: 600;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* 별점 섹션 */
.rating-section {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.2) 0%, rgba(184, 209, 190, 0.2) 100%);
    border-radius: 12px;
    border: 1px solid rgba(106, 157, 120, 0.2);
}

.stars {
    position: relative;
    font-size: 20px;
    line-height: 1;
}

.stars-bg {
    color: #e8dcc6;
}

.stars-fill {
    color: #d4a574;
    position: absolute;
    top: 0;
    left: 0;
    overflow: hidden;
    white-space: nowrap;
    transition: width 0.3s ease;
}

.rating-text {
    font-size: 16px;
    font-weight: 600;
    color: #4a7c5a;
    padding: 4px 12px;
    border-radius: 20px;
}

/* 메타 정보 */
.meta-info {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.meta-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    background: rgba(255, 255, 255, 0.7);
    border-radius: 10px;
    border: 1px solid rgba(220, 232, 223, 0.4);
    transition: all 0.2s ease;
}

.meta-item:hover {
    background: rgba(255, 255, 255, 0.9);
    border-color: rgba(106, 157, 120, 0.3);
}

.isbn-item {
    position: relative;
}

.copy-btn {
    position: absolute;
    right: 12px;
    top: 50%;
    transform: translateY(-50%);
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    border: none;
    border-radius: 6px;
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s ease;
    box-shadow: 0 2px 8px rgba(74, 124, 90, 0.2);
}

.copy-btn:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    transform: translateY(-50%) scale(1.05);
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.3);
}

.copy-btn:active {
    transform: translateY(-50%) scale(0.95);
}

.copy-icon {
    font-size: 14px;
    display: block;
}

.meta-label {
    font-size: 14px;
    font-weight: 600;
    color: #4a7c5a;
    min-width: 80px;
}

.meta-value {
    font-size: 14px;
    color: #2f4f3a;
    font-weight: 500;
}

/* 액션 섹션 */
.action-section {
    display: flex;
    gap: 16px;
    margin-top: 8px;
}

.like-btn,
.thread-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 20px;
    border-radius: 24px;
    font-size: 14px;
    font-weight: 600;
    text-decoration: none;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    cursor: pointer;
    border: none;
    flex: 1;
    justify-content: center;
}

.like-btn {
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.8) 0%, rgba(184, 209, 190, 0.8) 100%);
    color: #3d6a4b;
    border: 2px solid rgba(106, 157, 120, 0.3);
}

.like-btn:hover {
    background: linear-gradient(135deg, rgba(220, 232, 223, 1) 0%, rgba(184, 209, 190, 1) 100%);
    border-color: rgba(106, 157, 120, 0.5);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(106, 157, 120, 0.2);
}

.like-btn.liked {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    border-color: #4a7c5a;
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.2);
}

.like-btn.liked:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    border-color: #5a8c6a;
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(74, 124, 90, 0.3);
}

.thread-btn {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.2);
}

.thread-btn:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(74, 124, 90, 0.3);
}

/* 반응형 */
@media (max-width: 1024px) {
    .book-detail {
        grid-template-columns: 240px 1fr;
        gap: 32px;
    }

    .book-cover {
        max-width: 240px;
    }

    .title {
        font-size: 22px;
    }
}

@media (max-width: 768px) {
    .book-detail {
        grid-template-columns: 1fr;
        text-align: center;
        gap: 24px;
    }

    .book-cover {
        margin: 0 auto;
        max-width: 240px;
    }

    .title {
        font-size: 24px;
    }

    .action-section {
        flex-direction: column;
    }

    .meta-info {
        text-align: left;
    }
}

@media (max-width: 480px) {
    .book-cover {
        max-width: 200px;
    }

    .title {
        font-size: 20px;
    }

    .action-section {
        gap: 12px;
    }

    .like-btn,
    .thread-btn {
        padding: 10px 16px;
        font-size: 13px;
    }
}

/* 토스트 메시지 */
.toast-message {
    position: absolute;
    top: -60px;
    right: 0;
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    padding: 12px 16px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
    font-weight: 600;
    box-shadow: 0 6px 20px rgba(74, 124, 90, 0.4);
    backdrop-filter: blur(10px);
    z-index: 1000;
    white-space: nowrap;
    animation: toast-bounce-in 0.3s cubic-bezier(0.34, 1.56, 0.64, 1),
               toast-fade-out 0.3s ease-in-out 1.7s;
}

.toast-message::before {
    content: '';
    position: absolute;
    top: 100%;
    right: 20px;
    width: 0;
    height: 0;
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-top: 6px solid #3d6a4b;
}

.toast-icon {
    font-size: 16px;
}

.toast-text {
    font-size: 13px;
    letter-spacing: 0.3px;
}

@keyframes toast-bounce-in {
    0% {
        opacity: 0;
        transform: translateY(10px) scale(0.8);
    }
    60% {
        opacity: 1;
        transform: translateY(-5px) scale(1.05);
    }
    100% {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

@keyframes toast-fade-out {
    0% {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
    100% {
        opacity: 0;
        transform: translateY(-10px) scale(0.9);
    }
}
</style>