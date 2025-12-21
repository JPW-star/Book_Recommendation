<template>
    <BookItem v-for="book in props.books" :key="book.id" :book="book" />
</template>

<script setup>
import BookItem from '@/components/Category/BookItem.vue';

const props = defineProps({
    books: Array,
})
</script>

<style scoped></style>