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

<style scoped></style>