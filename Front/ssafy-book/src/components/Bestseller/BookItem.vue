<template>

    <div class="book-card">
        <RouterLink :to="{ name: 'bookDetail', params: { id: book.id } }">
            <h2>{{ book.title }}</h2>
            <div class="book-cover">
                <img :src="book.cover" :alt="book.title">
            </div>
            <p class="author">{{ book.author }}</p>
        </RouterLink>


        <form v-if="book" @submit.prevent="likeBooks(book)">
            <input type="submit" :value="book.liked ? '좋아요 취소' : '좋아요'">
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
    background: white;
    border-radius: 1rem;
    overflow: hidden;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    transition: all 0.3s ease;
    display: flex;
    flex-direction: column;
}

.book-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.15);
}

.book-card a {
    text-decoration: none;
    color: inherit;
    display: flex;
    flex-direction: column;
    flex: 1;
}

.book-cover {
    width: 100%;
    aspect-ratio: 3 / 4;
    overflow: hidden;
    background: #f5f5f5;
}

.book-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease;
}

.book-card:hover .book-cover img {
    transform: scale(1.05);
}

.book-card h2 {
    font-size: 1rem;
    font-weight: 600;
    color: #333;
    padding: 1rem 1rem 0.5rem;
    line-height: 1.4;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    min-height: 3.5rem;
}

.author {
    font-size: 0.85rem;
    color: #888;
    padding: 0 1rem 1rem;
    margin: 0;
}

form {
    padding: 0 1rem 1rem;
    margin-top: auto;
}

input[type="submit"] {
    width: 100%;
    padding: 0.75rem;
    border: none;
    border-radius: 0.5rem;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

input[type="submit"]:hover {
    opacity: 0.9;
    transform: scale(1.02);
}

input[type="submit"]:active {
    transform: scale(0.98);
}
</style>