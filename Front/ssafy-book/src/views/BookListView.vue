<template>
    <div>
        <h1>BookListView</h1>
        <CategoryBooks />
        <hr>
        <BookList :books="filteredBooks" />
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { ref, computed } from 'vue';
import CategoryBooks from '@/components/Landing/CategoryBooks.vue';
import BookList from '@/components/Books/BookList.vue';

const bookStore = useBookStore()
const route = useRoute()

onMounted(() => {
    bookStore.loadBooks()
})

// books에 데이터가 담겼을 경우
// computed : ref()가 변하면 값을 계산해서 자동으로 업데이트 되는 변수
const filteredBooks = computed(() => {

    console.log(route.query.category)
    console.log(bookStore.books)
    const targetCategory = Number(route.query.category)

    if (targetCategory === 0) {
        return bookStore.books
    }

    return bookStore.books.filter((book) => {
        return book.fields.category === targetCategory
    })
})

</script>

<style scoped></style>