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

<style scoped></style>