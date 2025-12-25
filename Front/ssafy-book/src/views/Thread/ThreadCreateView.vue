<template>
    <div class="thread-create-container">
        <div class="header">
            <h1>독서 기록 작성</h1>
            <p class="subtitle">나만의 독서 경험을 기록해보세요</p>
        </div>

        <div class="content-wrapper">
            <div class="left" v-if="book">
                <div class="book-card">
                    <div class="book-img">
                        <img :src="book.cover" :alt="book.title">
                    </div>
                    <div class="book-info">
                        <h3>{{ book.title }}</h3>
                        <p class="author">{{ book.author }}</p>
                    </div>
                    <button class="detail-btn">도서 자세히 보기</button>
                </div>
            </div>

            <div class="right">
                <form @submit.prevent="createThread" class="thread-form">
                    <div class="form-group">
                        <label for="thread-title">제목</label>
                        <input type="text" v-model.trim="title" id="thread-title" placeholder="독서 기록 제목을 입력하세요"
                            required>
                    </div>

                    <div class="form-group">
                        <label for="thread-content">내용</label>
                        <textarea id="thread-content" v-model.trim="content" placeholder="책을 읽고 느낀 점을 자유롭게 작성해주세요"
                            rows="10" required></textarea>
                    </div>

                    <div class="form-group">
                        <label for="thread-date">독서 완료일</label>
                        <input type="date" v-model.trim="readDate" id="thread-date" required>
                    </div>

                    <button type="submit" class="submit-btn">
                        <span>작성 완료</span>
                    </button>
                </form>
            </div>
        </div>
    </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useBookStore } from '@/stores/book';
import { useUserStore } from '@/stores/user';
import { useRoute, onBeforeRouteLeave } from 'vue-router';

const threadStore = useThreadStore()
const bookStore = useBookStore()
const userStore = useUserStore()
const route = useRoute()

const title = ref('')
const content = ref('')
const readDate = ref('')
const isSubmitting = ref(false)

onMounted(() => {
    bookStore.getBooks()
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
    isSubmitting.value = true
    const payload = {
        title: title.value,
        content: content.value,
        bookId: Number(route.params.bookId),
        readDate: readDate.value,
    }
    threadStore.createThread(payload)
}

onBeforeRouteLeave(() => {
    if (!isSubmitting.value && (content.value.trim().length > 0 || title.value.trim().length > 0)) {
        const leave = window.confirm('작성 중인 글이 있습니다. 정말 나가시겠습니까?')
        if (!leave) {
            return false
        }
    }
})
</script>

<style scoped>
.thread-create-container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 40px 20px;
}

.header {
    text-align: center;
    margin-bottom: 50px;
}

.header h1 {
    font-size: 2.5rem;
    font-weight: 700;
    color: #1a1a1a;
    margin-bottom: 10px;
}

.subtitle {
    font-size: 1.1rem;
    color: #666;
    margin: 0;
}

.content-wrapper {
    display: grid;
    grid-template-columns: 350px 1fr;
    gap: 40px;
    align-items: start;
}

/* Left - Book Card */
.left {
    position: sticky;
    top: 20px;
}

.book-card {
    background: white;
    border-radius: 16px;
    padding: 30px;
    box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 20px;
}

.book-img {
    width: 100%;
    max-width: 200px;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.book-img img {
    width: 100%;
    height: auto;
    display: block;
}

.book-info {
    text-align: center;
    width: 100%;
}

.book-info h3 {
    font-size: 1.3rem;
    font-weight: 600;
    color: #1a1a1a;
    margin: 0 0 8px 0;
    line-height: 1.4;
}

.author {
    font-size: 1rem;
    color: #666;
    margin: 0;
}

.detail-btn {
    width: 100%;
    padding: 12px 24px;
    background: #f8f9fa;
    color: #495057;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    font-size: 0.95rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
}

.detail-btn:hover {
    background: #e9ecef;
    border-color: #adb5bd;
}

/* Right - Form */
.right {
    background: white;
    border-radius: 16px;
    padding: 40px;
    box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);
}

.thread-form {
    display: flex;
    flex-direction: column;
    gap: 30px;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.form-group label {
    font-size: 1rem;
    font-weight: 600;
    color: #333;
}

.form-group input[type="text"],
.form-group input[type="date"],
.form-group textarea {
    width: 100%;
    padding: 14px 16px;
    font-size: 1rem;
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    transition: all 0.3s ease;
    font-family: inherit;
    background: #fafafa;
}

.form-group input:focus,
.form-group textarea:focus {
    outline: none;
    border-color: #4a90e2;
    background: white;
    box-shadow: 0 0 0 3px rgba(74, 144, 226, 0.1);
}

.form-group textarea {
    resize: vertical;
    min-height: 200px;
    line-height: 1.6;
}

.form-group input::placeholder,
.form-group textarea::placeholder {
    color: #aaa;
}

.submit-btn {
    padding: 16px 32px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 1.1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    margin-top: 10px;
}

.submit-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.submit-btn:active {
    transform: translateY(0);
}

/* Responsive Design */
@media (max-width: 968px) {
    .content-wrapper {
        grid-template-columns: 1fr;
        gap: 30px;
    }

    .left {
        position: static;
    }

    .book-card {
        flex-direction: row;
        padding: 20px;
    }

    .book-img {
        max-width: 120px;
    }

    .book-info {
        text-align: left;
        flex: 1;
    }

    .detail-btn {
        width: auto;
        align-self: flex-start;
    }
}

@media (max-width: 640px) {
    .thread-create-container {
        padding: 20px 15px;
    }

    .header h1 {
        font-size: 1.8rem;
    }

    .subtitle {
        font-size: 0.95rem;
    }

    .right {
        padding: 25px 20px;
    }

    .book-card {
        flex-direction: column;
    }

    .book-img {
        max-width: 180px;
    }

    .book-info {
        text-align: center;
    }

    .detail-btn {
        width: 100%;
    }
}
</style>