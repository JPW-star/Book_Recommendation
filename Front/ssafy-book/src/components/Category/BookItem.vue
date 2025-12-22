<template>
    <RouterLink :to="{ name: 'bookDetail', params: { id: book.id } }">
        <div class="book-card">
            <div class="book-cover">
                <img :src="book.cover" :alt="book.title" />
            </div>

            <div class="book-info">
                <h3 class="book-title">{{ book.title }}</h3>
                <p class="book-author">{{ book.author }}</p>
                <p class="book-meta">
                    <span class="book-publisher">{{ book.publisher }}</span>
                    <span class="book-divider">|</span>
                    <span class="book-date">{{ book.pubdate }}</span>
                </p>
            </div>

        </div>
    </RouterLink>

</template>

<script setup>
defineProps({
    book: Object,
})
</script>

<style scoped></style>