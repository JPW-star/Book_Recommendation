<template>
    <div class="book-box" v-if="book">
        <div class="book-img">
            <img :src="book.cover" :alt="book.title">
        </div>

        <h2 class="book-title">{{ book.title }}</h2>
        <p class="book-author">{{ book.author }}</p>
        <div class="book-pub">
            <span class="book-publisher">{{ book.publisher }}</span>
            <span class="divider">|</span>
            <span class="book-pubdate">{{ book.pubdate }}</span>
        </div>

        <button @click="goToBookDetail(book.id)">자세히 보기</button>

    </div>
</template>

<script setup>
import { defineProps } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter()

defineProps({
    book: Object,
})

const goToBookDetail = function (bookId) {
    router.push({
        name: 'bookDetail', params: { id: bookId }
    })
}
</script>

<style scoped>
.book-box {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
}

.book-img {
    width: 100%;
    max-width: 180px;
    aspect-ratio: 3/4;
    overflow: hidden;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.book-img img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.book-title {
    font-size: 1.1rem;
    font-weight: 600;
    text-align: center;
    color: #333;
    margin: 0;
    line-height: 1.4;
}

.book-author {
    font-size: 0.9rem;
    color: #666;
    margin: 0;
}

.book-pub {
    display: flex;
    gap: 0.5rem;
    font-size: 0.85rem;
    color: #999;
}

.divider {
    color: #ddd;
}

button {
    position: relative;
    padding: 14px 32px;
    background: linear-gradient(135deg, #4a7c5a 0%, #6a9d78 100%);
    color: white;
    border: none;
    border-radius: 25px;
    cursor: pointer;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 0.5px;
    transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    box-shadow: 
        0 6px 20px rgba(74, 124, 90, 0.25),
        inset 0 1px 0 rgba(255, 255, 255, 0.2);
    overflow: hidden;
    text-transform: uppercase;
    backdrop-filter: blur(10px);
}

button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
    transition: left 0.6s ease;
}

button::after {
    content: '📖';
    position: absolute;
    right: 12px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 14px;
    opacity: 0;
    transition: all 0.3s ease;
}

button:hover::before {
    left: 100%;
}

button:hover::after {
    opacity: 1;
    right: 10px;
}

button:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #7aad88 100%);
    transform: translateY(-3px) scale(1.02);
    box-shadow: 
        0 10px 30px rgba(74, 124, 90, 0.35),
        inset 0 1px 0 rgba(255, 255, 255, 0.3);
    letter-spacing: 1px;
}

button:active {
    transform: translateY(-1px) scale(1.01);
    box-shadow: 
        0 6px 20px rgba(74, 124, 90, 0.25),
        inset 0 1px 0 rgba(255, 255, 255, 0.2);
}
</style>