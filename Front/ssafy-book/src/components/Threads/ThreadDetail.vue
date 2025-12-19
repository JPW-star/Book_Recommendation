<template>
    <div v-if="props.thread">
        <h3>{{ props.thread.fields.title }}</h3>
        <p>{{ props.thread.fields.content }}</p>
        <hr>
        <h4>책 정보</h4>
        <p>{{ book.fields.title }}</p>
        <p>{{ book.fields.author }} | {{ book.fields.publisher }} | {{ book.fields.pub_date }}</p>
        <p>{{ book.fields.subTitle }}</p>
        <img :src="book.fields.cover" :alt="book.fields.title">

    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { onMounted, computed } from 'vue';

const bookStore = useBookStore()

const props = defineProps({
    thread: Object,
})

onMounted(() => {
    bookStore.loadBooks()
})

const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.pk === props.thread.fields.book
    })
})
</script>

<style scoped></style>