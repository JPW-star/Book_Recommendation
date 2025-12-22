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

<style scoped></style>