<template>
    <div>
        <h2>BestSellers</h2>
        <BookList :books="bookStore.books.slice(0, 5)" />
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';
import BookList from '@/components/Books/BookList.vue';

const bookStore = useBookStore()

onMounted(() => {
    bookStore.loadBooks()
})

</script>

<style scoped></style>