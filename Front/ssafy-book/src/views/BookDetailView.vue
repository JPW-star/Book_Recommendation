<template>
    <div>
        <!-- top -->
        <div class="top">
            <Book :book="book" />
        </div>

        <!-- bottom -->
        <div class="bottom">
            <div class="left">
                <Author />
                <button>음악 추천</button>
            </div> <!-- .left end -->

            <div class="right">
                <BookDescription />
                <ThreadList />
            </div><!-- .right end -->
        </div>
    </div>
</template>

<script setup>
import Author from '@/components/BookDetail/Author.vue';
import Book from '@/components/BookDetail/Book.vue';
import BookDescription from '@/components/BookDetail/BookDescription.vue';
import ThreadList from '@/components/BookDetail/ThreadList.vue';

import { useRoute } from 'vue-router';
import { useBookStore } from '@/stores/book';
import { onMounted, computed } from 'vue';

const route = useRoute()
const bookStore = useBookStore()

onMounted(() => {
    bookStore.getBooks()
})

const book = computed(() => {
    const bookId = Number(route.params.id)
    return bookStore.books.find((book) => {
        return book.id === bookId
    })
})

</script>

<style scoped></style>