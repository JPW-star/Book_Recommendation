<template>
    <div class="thread-create-container">
        <!-- Background Elements -->
        <div class="bg-elements">
            <div class="bg-circle bg-circle--1"></div>
            <div class="bg-circle bg-circle--2"></div>
        </div>

        <div class="header">
            <h1>독서 기록 작성</h1>
            <p class="subtitle">지혜의 정원에 당신의 생각을 심어보세요.</p>
        </div>

        <div class="content-wrapper">
            <div class="left" v-if="book">
                <div class="book-card card-framer">
                    <div class="book-img">
                        <img :src="book.cover" :alt="book.title">
                    </div>
                    <div class="book-info">
                        <h3>{{ book.title }}</h3>
                        <p class="author">{{ book.author }}</p>
                    </div>
                    <button class="detail-btn" @click="$router.push({ name: 'bookDetail', params: { id: book.id } })">
                        도서 자세히 보기
                    </button>
                </div>
            </div>

            <div class="right">
                <div class="form-container card-framer">
                    <form @submit.prevent="createThread" class="thread-form">
                        <div class="form-group">
                            <label for="thread-title">기록 제목</label>
                            <input type="text" v-model.trim="title" id="thread-title"
                                placeholder="당신의 생각이 담긴 제목을 지어주세요." required class="input-field">
                        </div>

                        <div class="form-group">
                            <label for="thread-content">사유의 기록</label>
                            <textarea id="thread-content" v-model.trim="content"
                                placeholder="책을 읽으며 마음속에 피어난 생각들을 자유롭게 적어주세요." rows="10" required
                                class="input-field"></textarea>
                        </div>

                        <div class="form-group">
                            <label for="thread-date">독서 완료일</label>
                            <input type="date" v-model.trim="readDate" id="thread-date" required class="input-field">
                        </div>

                        <button type="submit" class="submit-btn" :disabled="isSubmitting">
                            <span v-if="!isSubmitting">정원에 기록하기</span>
                            <span v-else>기록 중...</span>
                        </button>
                    </form>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useBookStore } from '@/stores/book';
import { useUserStore } from '@/stores/user';
import { useRoute, useRouter, onBeforeRouteLeave } from 'vue-router';

const threadStore = useThreadStore()
const bookStore = useBookStore()
const userStore = useUserStore()
const route = useRoute()
const router = useRouter()

const title = ref('')
const content = ref('')
const readDate = ref(new Date().toISOString().split('T')[0]) // 기본값 오늘 날짜
const isSubmitting = ref(false)

onMounted(() => {
    // bookId가 있는 경우 해당 도서 정보를 가져오기 위해
    if (bookStore.books.length === 0) {
        bookStore.getBooks()
    }
    userStore.getUser()
})

const user = computed(() => {
    return userStore.user
})

const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.id === Number(route.params.bookId)
    })
})

const createThread = function () {
    if (isSubmitting.value) return
    isSubmitting.value = true

    const payload = {
        title: title.value,
        content: content.value,
        bookId: Number(route.params.bookId),
        readDate: readDate.value,
    }

    // API 호출 후 성공 시 이동 등의 로직은 Store에서 처리하거나 여기서 추가
    threadStore.createThread(payload)
}

onBeforeRouteLeave(() => {
    if (!isSubmitting.value && (content.value.trim().length > 0 || title.value.trim().length > 0)) {
        const leave = window.confirm('작성 중인 기록이 있습니다. 정말 정원을 나가시겠습니까?')
        if (!leave) {
            return false
        }
    }
})
</script>

<style scoped>
.thread-create-container {
    min-height: 100vh;
    background: linear-gradient(135deg, #fdfcf8 0%, #f3ede0 100%);
    padding: 120px 20px 60px;
    /* 헤더 가림 현상 해결 */
    position: relative;
    overflow-x: hidden;
}

/* Background Elements */
.bg-elements {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 0;
}

.bg-circle {
    position: absolute;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.4;
}

.bg-circle--1 {
    width: 600px;
    height: 600px;
    background: #e8dcc6;
    top: -100px;
    right: -100px;
}

.bg-circle--2 {
    width: 500px;
    height: 500px;
    background: #b8d1be;
    bottom: -100px;
    left: -100px;
}

.header {
    text-align: center;
    margin-bottom: 60px;
    position: relative;
    z-index: 10;
}

.header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 3rem;
    font-weight: 700;
    color: #1a2c21;
    margin-bottom: 15px;
    letter-spacing: -0.02em;
}

.subtitle {
    font-size: 1.2rem;
    color: #4a7c5a;
    font-weight: 500;
    opacity: 0.8;
}

.content-wrapper {
    max-width: 1100px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: 320px 1fr;
    gap: 40px;
    position: relative;
    z-index: 10;
}

/* Glassmorphism Frame */
.card-framer {
    background: rgba(255, 255, 255, 0.7);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.5);
    border-radius: 24px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
}

/* Left - Book Card */
.left {
    position: sticky;
    top: 100px;
}

.book-card {
    padding: 30px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 25px;
    text-align: center;
}

.book-img {
    width: 100%;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
    transition: transform 0.3s ease;
}

.book-img:hover {
    transform: scale(1.02);
}

.book-img img {
    width: 100%;
    height: auto;
    display: block;
}

.book-info h3 {
    font-family: 'Playfair Display', serif;
    font-size: 1.4rem;
    color: #1a2c21;
    margin-bottom: 8px;
    line-height: 1.3;
}

.author {
    font-size: 1rem;
    color: #6a9d78;
    font-weight: 500;
}

.detail-btn {
    width: 100%;
    padding: 12px;
    background: transparent;
    color: #3d6a4b;
    border: 1.5px solid #b8d1be;
    border-radius: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
}

.detail-btn:hover {
    background: #f0f5f1;
    border-color: #4a7c5a;
    color: #2f4f3a;
}

/* Right - Form */
.right {
    height: 100%;
}

.form-container {
    padding: 50px;
}

.thread-form {
    display: flex;
    flex-direction: column;
    gap: 35px;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.form-group label {
    font-size: 1.1rem;
    font-weight: 600;
    color: #2f4f3a;
    padding-left: 4px;
}

.input-field {
    width: 100%;
    padding: 16px 20px;
    font-size: 1.05rem;
    background: rgba(255, 255, 255, 0.8);
    border: 1.5px solid #dce8df;
    border-radius: 14px;
    transition: all 0.3s ease;
    color: #1a2c21;
    font-family: inherit;
}

.input-field:focus {
    outline: none;
    border-color: #4a7c5a;
    background: #fff;
    box-shadow: 0 0 0 4px rgba(74, 124, 90, 0.1);
}

.input-field::placeholder {
    color: #8fb89a;
    font-style: italic;
    font-family: 'Playfair Display', serif;
    /* 예시 글자에 서리프 폰트 적용하여 더 감성적으로 */
    font-weight: 400;
    opacity: 0.7;
}

/* Date input specific placeholder color for some browsers */
input[type="date"].input-field:invalid::-webkit-datetime-edit {
    color: #8fb89a;
    font-style: italic;
    font-family: inherit;
}

textarea.input-field {
    resize: none;
    line-height: 1.7;
}

.submit-btn {
    margin-top: 15px;
    padding: 18px;
    background: linear-gradient(135deg, #4a7c5a 0%, #2f4f3a 100%);
    color: white;
    border: none;
    border-radius: 14px;
    font-size: 1.2rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.4s cubic-bezier(0.23, 1, 0.32, 1);
    box-shadow: 0 8px 20px rgba(74, 124, 90, 0.25);
}

.submit-btn:hover:not(:disabled) {
    transform: translateY(-3px);
    box-shadow: 0 12px 28px rgba(74, 124, 90, 0.35);
}

.submit-btn:disabled {
    opacity: 0.7;
    cursor: not-allowed;
    background: #9ca3af;
}

/* Responsive Design */
@media (max-width: 1024px) {
    .content-wrapper {
        grid-template-columns: 1fr;
    }

    .left {
        position: static;
    }

    .book-card {
        flex-direction: row;
        text-align: left;
    }

    .book-img {
        max-width: 150px;
    }

    .book-info {
        flex: 1;
    }

    .detail-btn {
        width: auto;
    }
}

@media (max-width: 768px) {
    .header h1 {
        font-size: 2.2rem;
    }

    .form-container {
        padding: 30px 20px;
    }

    .book-card {
        flex-direction: column;
        text-align: center;
    }
}
</style>