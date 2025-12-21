<template>
    <div>
        <h1>create thread</h1>

        <div class="left" v-if="book">
            <div class="book-img">
                <img :src="book.cover" :alt="book.title">
            </div>
            <div class="book-info">
                <h3>{{ book.title }}</h3>
                <p>{{ book.author }}</p>
            </div>

            <button>도서 자세히 보기</button>
        </div><!-- .left end-->

        <div class="right">
            <form @submit.prevent="createThread">
                <label for="thread-title">title: </label>
                <input type="text" v-model="title" id="thread-title"> <br>

                <label for="thread-content">content: </label>
                <textarea id="thread-content" v-model="content"></textarea> <br>

                <label for="thread-date">reading date: </label>
                <input type="date" v-model="readDate">

                <input type="submit" class="submit-btn" value="submit">
            </form>
        </div><!-- .right end-->
    </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useBookStore } from '@/stores/book';
import { useRoute } from 'vue-router';

const threadStore = useThreadStore()
const bookStore = useBookStore()
const route = useRoute()

const title = ref('')
const content = ref('')
const readDate = ref('')

onMounted(() => {
    bookStore.getBooks()
})

const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.id === Number(route.params.bookId)
    })
})

const createThread = function () {
    const payload = {
        title: title.value,
        content: content.value,
        bookId: Number(route.params.bookId),
        readDate: readDate.value,
    }
    threadStore.createThread(payload)
}
</script>

<style scoped></style>