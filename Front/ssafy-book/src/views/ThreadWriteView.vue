<template>
    <div>
        <h1>ThreadWriteView</h1>

        <form @submit.prevent="writeThread">
            <h3><label for="title"></label>제목</h3>
            <input type="text" id="title" v-model.trim="title">

            <h3><label for="content"></label>내용</h3>
            <textarea id="content" v-model.trim="content"></textarea>

            <!-- https://developer.mozilla.org/ko/docs/Web/HTML/Reference/Elements/input/date -->
            <h3><label for="date"></label>읽은 날짜</h3>
            <input type="date" id="date" v-model.trim="date">

            <br>

            <input type="submit" value="작성">
        </form>

        <hr>

        <h3>도서 정보</h3>
        <img :src="book.fields.cover" :alt="book.pk">
        <p>{{ book.fields.title }}</p>
        <p>{{ book.fields.author }} | {{ book.fields.publisher }} | {{ book.fields.pub_date }}</p>
        <p>{{ book.fields.subTitle }}</p>
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { useRoute } from 'vue-router';
import { ref, onMounted, computed } from 'vue';

const route = useRoute()
const bookStore = useBookStore()
const title = ref('')
const content = ref('')
const date = ref('')

onMounted(() => {
    bookStore.loadBooks()
})

const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.pk === Number(route.params.bookId)
    })
})

const writeThread = function () {
    // django에 POST 요청을 보내는 게시글 작성 기능 구현 필요
    console.log(title.value)
    console.log(content.value)
    console.log(date.value)
}


</script>

<style scoped></style>