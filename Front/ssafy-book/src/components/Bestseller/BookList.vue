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

<style scoped>
div {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 1.5rem;
    padding: 1rem 2rem 3rem;
    max-width: 1400px;
    margin: 0 auto;
}

@media (max-width: 768px) {
    div {
        grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
        gap: 1rem;
        padding: 1rem;
    }
}
</style>