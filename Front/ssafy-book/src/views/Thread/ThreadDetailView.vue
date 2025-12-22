<template>
    <div>
        <div class="left">
            <Profile :thread="thread" />
            <Book :book="book" />
        </div>
        <hr>
        <div class="right">
            <Thread :thread="thread" />
            <Comment :thread="thread" :book="book" />
        </div>
    </div>
</template>

<script setup>
import Comment from '@/components/ThreadDetail/Comment/Comment.vue';
import Profile from '@/components/ThreadDetail/Profile.vue';
import Book from '@/components/ThreadDetail/Book.vue';
import Thread from '@/components/ThreadDetail/Thread.vue';

import { onMounted, computed } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useBookStore } from '@/stores/book';
import { useRoute } from 'vue-router';

const route = useRoute()
const threadStore = useThreadStore()
const bookStore = useBookStore()

onMounted(() => {
    bookStore.getBooks()
    threadStore.getThreads()
})

const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.id === Number(route.params.bookId)
    })
})

const thread = computed(() => {
    return threadStore.threads.find((thread) => {
        return thread.id === Number(route.params.threadId)
    })
})

</script>

<style scoped></style>