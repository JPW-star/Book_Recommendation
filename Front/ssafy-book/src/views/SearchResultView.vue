<template>
    <div>
        <h1 v-if="target.length > 0">"{{ target }}" search result</h1>

        <p v-if="filteredBooks.length === 0">
            검색 결과가 없습니다.
        </p>

        <ul v-else>
            <li v-for="book in filteredBooks" :key="book.id">
                <div class="book-img">
                    <img :src="book.cover" :alt="book.title">
                </div>
                <div class="book-info">
                    <h3>{{ book.title }}</h3>
                    <p>{{ book.author }}</p>
                </div>
            </li>
        </ul>
    </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useBookStore } from '@/stores/book'

const route = useRoute()
const bookStore = useBookStore()

onMounted(() => {
    bookStore.getBooks()
})

const target = computed(() => {
    return route.query.target || ""
})


const filteredBooks = computed(() => {
    if (!target.value) return []

    return bookStore.books.filter((book) => {
        return (
            book.title.includes(target.value) ||
            book.author.includes(target.value)
        )
    })
})
</script>

<style scoped>
h1 {
    margin-top: 100px;
}
</style>