<template>
    <RouterLink :to="{ name: 'bookDetail', params: { id: book.id } }">
        <div class="book-card">
            <h2>{{ book.title }}</h2>
            <div class="book-cover">
                <img :src="book.cover" :alt="book.title">
            </div>
            <p class="author">{{ book.author }}</p>
        </div>
    </RouterLink>
</template>

<script setup>
defineProps({
    book: Object,
}
)
</script>

<style scoped></style>