<template>
    <div>
        <ul>
            <li v-for="book in props.books" :key="book.id">
                <RouterLink :to="{ name: 'bookDetail', params: { bookId: book.pk } }">{{ book.fields.title }}
                </RouterLink>
            </li>
        </ul>
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';

const props = defineProps({
    books: Array,
})
</script>

<style scoped></style>