<template>
    <div>
        <Book />
        <Author />
        <button>음악 추천</button>
        <BookDescription />
        <ThreadList />
    </div>
</template>

<script setup>
import Author from '@/components/BookDetail/Author.vue';
import Book from '@/components/BookDetail/Book.vue';
import BookDescription from '@/components/BookDetail/BookDescription.vue';
import ThreadList from '@/components/BookDetail/ThreadList.vue';


</script>

<style scoped></style>