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
    padding: 0.6rem 1.5rem;
    background-color: #43a047;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.9rem;
    font-weight: 500;
    transition: background-color 0.2s;
}

button:hover {
    background-color: #2e7d32;
}
</style>