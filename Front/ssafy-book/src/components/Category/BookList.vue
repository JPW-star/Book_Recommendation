<template>
    <div class="books-grid">
        <BookItem v-for="book in props.books" :key="book.id" :book="book" />
    </div>
    <p v-if="!props.books?.length" class="empty">No books found.</p>
</template>

<script setup>
import BookItem from '@/components/Category/BookItem.vue';

const props = defineProps({
    books: Array,
})
</script>

<style scoped>
.books-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
}

.empty {
    text-align: center;
    color: #888;
    margin: 20px 0 0;
}

@media (max-width: 768px) {
    .books-grid {
        grid-template-columns: 1fr;
    }
}
</style>