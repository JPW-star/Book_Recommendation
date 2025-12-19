<template>
    <div>
        <h1>BookDetailView</h1>

        <button @click="writeThread(book.pk)">Thread 작성</button>

        <h2>{{ book.fields.title }}</h2>
        <p>{{ book.fields.description }}</p>
        <img :src="book.fields.cover" :alt="book.fields.author"></img>
        <p>출판사: {{ book.fields.publisher }}</p>
        <p>출판일: {{ book.fields.pub_date }}</p>
        <p>ISBN: {{ book.fields.isbn }}</p>
        <p>고객 리뷰 평점: {{ book.fields.customer_review_rank }}</p>

        <hr>

        <h3>작가 정보</h3>
        <p>{{ book.fields.author }}</p>
        <p>{{ book.fields.author_info }}</p>
        <img :src="book.fields.author_photo" :alt="book.fields.author">

    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';

const bookStore = useBookStore()
const route = useRoute()
const router = useRouter()

onMounted(() => {
    bookStore.loadBooks()
})


const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.pk === Number(route.params.bookId)
    })
})

const writeThread = function (bookPk) {
    router.push({ name: 'threadWrite', params: { bookId: bookPk } })
}

</script>

<style scoped></style>