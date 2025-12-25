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
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
}

.empty {
    text-align: center;
    color: #6a9d78;
    margin: 60px 0;
    font-size: 16px;
    font-weight: 500;
    position: relative;
    padding: 40px;
    background: rgba(220, 232, 223, 0.2);
    border-radius: 16px;
    border: 2px dashed rgba(106, 157, 120, 0.3);
}

.empty::before {
    content: '📚';
    display: block;
    font-size: 48px;
    margin-bottom: 16px;
    opacity: 0.7;
}

@media (max-width: 1024px) {
    .books-grid {
        grid-template-columns: repeat(2, 1fr);
        gap: 20px;
    }
}

@media (max-width: 768px) {
    .books-grid {
        grid-template-columns: 1fr;
        gap: 20px;
    }
    
    .empty {
        margin: 40px 0;
        padding: 30px 20px;
    }
}
</style>