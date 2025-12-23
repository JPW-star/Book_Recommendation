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

<style scoped>
.bestseller-header {
    text-align: center;
    padding: 3rem 1rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    margin-bottom: 2rem;
    border-radius: 0 0 2rem 2rem;
}

.bestseller-header h1 {
    font-size: 2.5rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.5rem;
}

.bestseller-header p {
    font-size: 1rem;
    opacity: 0.9;
}

div > p {
    text-align: center;
    color: #666;
    font-size: 1.1rem;
    padding: 2rem;
}
</style>