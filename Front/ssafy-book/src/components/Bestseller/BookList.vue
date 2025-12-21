<template>
    <div>
        <BookItem v-for="book in props.books" :key="book.id" :book="book" />
    </div>
</template>

<script setup>
import { defineProps } from 'vue';
import BookItem from '@/components/Bestseller/BookItem.vue';

const props = defineProps({
    books: Array,
})
</script>

<style scoped></style>