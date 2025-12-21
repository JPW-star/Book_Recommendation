<template>
    <div class="category">
        <aside class="sidebar">
            <CategoryList />
        </aside>

        <main class="books">
            <BookList :books="filteredBooks" />
        </main>
    </div>
</template>

<script setup>
import BookList from '@/components/Category/BookList.vue';
import CategoryList from '@/components/Category/CategoryList.vue';
import { useBookStore } from '@/stores/book';
import { onMounted, computed } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute()
const bookStore = useBookStore()

onMounted(() => {
    bookStore.getBooks()
})


const filteredBooks = computed(() => {
    const targetCategory = Number(route.query.category)

    if (!targetCategory) {
        return bookStore.books
    }

    return bookStore.books.filter((book) => {
        return book.category === targetCategory
    })
})



</script>

<style scoped></style>