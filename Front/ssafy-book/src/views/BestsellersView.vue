<template>
    <div>
        <div class="bestseller-header">
            <h1>bestseller</h1>
            <p>(예시) 일주일 간 평점이 높은 책 10권을 소개합니다.</p>
        </div>

        <BookList v-if="bookStore.topBooks.length > 0" :books="bookStore.topBooks" />
        <p v-else>도서를 불러오는 중...</p>
    </div>
</template>

<script setup>
import BookList from '@/components/Bestseller/BookList.vue';

import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';

const bookStore = useBookStore()

onMounted(() => {
    bookStore.getTopBooks()
})

</script>

<style scoped></style>