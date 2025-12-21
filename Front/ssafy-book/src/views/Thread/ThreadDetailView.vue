<template>
    <div>
        <div class="left">
            <Author :book="book" />
            <Book :book="book" />
        </div>

        <div class="right">
            <Thread :thread="thread" />
            <Comment :thread="thread" :book="book" />
        </div>
    </div>
</template>

<script setup>
import Comment from '@/components/ThreadDetail/Comment/Comment.vue';
import Author from '@/components/ThreadDetail/Author.vue';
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

const threadIdx = route.params.threadId
const bookIdx = route.params.bookId

const book = computed(() => {
    return bookStore.books.find(() => {
        return bookIdx === route.params.bookId
    })
})

const thread = computed(() => {
    return threadStore.threads.find(() => {
        return threadIdx === route.params.threadId
    })
})

</script>

<style scoped></style>