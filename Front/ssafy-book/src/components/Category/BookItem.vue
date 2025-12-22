<template>
    <div class="book-card">
        <RouterLink :to="{ name: 'bookDetail', params: { id: book.id } }">
            <div class="book-cover">
                <img :src="book.cover" :alt="book.title" />
            </div>

            <div class="book-info">
                <h3 class="book-title">{{ book.title }}</h3>
                <p class="book-author">{{ book.author }}</p>
                <p class="book-meta">
                    <span class="book-publisher">{{ book.publisher }}</span>
                    <span class="book-divider">|</span>
                    <span class="book-date">{{ book.pubdate }}</span>
                </p>
            </div>
        </RouterLink>
        <form v-if="book" @submit.prevent="likeBooks(book)">
            <input type="submit" :value="book.is_liked ? '좋아요 취소' : '좋아요'">
        </form>
    </div>

</template>

<script setup>

import { useUserStore } from '@/stores/user';

const userStore = useUserStore()

defineProps({
    book: Object,
})

const likeBooks = function (book) {
    userStore.likeBooks(book)
}
</script>

<style scoped>
.book-card {
    background: #fff;
    border: 1px solid #e8e8e8;
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.06);
    display: flex;
    flex-direction: column;
    transition: transform 180ms ease, box-shadow 180ms ease;
}

.book-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.08);
}

.book-card a {
    color: inherit;
    text-decoration: none;
    display: block;
}

.book-cover {
    width: 100%;
    height: 220px;
    background: #f4f4f4;
    overflow: hidden;
}

.book-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

.book-info {
    padding: 16px;
}

.book-title {
    margin: 0 0 8px;
    font-size: 16px;
    font-weight: 700;
    color: #1f1f1f;
}

.book-author {
    margin: 0 0 6px;
    font-size: 14px;
    color: #555;
}

.book-meta {
    margin: 0;
    font-size: 13px;
    color: #888;
    display: flex;
    gap: 6px;
    align-items: center;
}

.book-divider {
    color: #d0d0d0;
}

form {
    padding: 0 16px 16px;
    margin-top: auto;
}

input[type="submit"] {
    width: 100%;
    height: 40px;
    border-radius: 10px;
    border: 1px solid #2f4f3a;
    background: #2f4f3a;
    color: #fff;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 120ms ease, box-shadow 120ms ease;
}

input[type="submit"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 18px rgba(47, 79, 58, 0.2);
}

@media (max-width: 768px) {
    .book-cover {
        height: 200px;
    }
}
</style>