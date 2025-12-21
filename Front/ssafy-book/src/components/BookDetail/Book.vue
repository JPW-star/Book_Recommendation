<template>
    <div class="book-detail" v-if="book">
        <div class="book-cover">
            <img :src="props.book.cover" alt="도서 이미지">
        </div>
        <div class="book-info">
            <p>{{ props.book.subTitle }}</p>
            <h2>{{ props.book.title }}</h2>
            <p>{{ props.book.author }}</p>
            <p><span>출판사:</span>{{ props.book.publisher }}</p>
            <p><span>출판일:</span>{{ props.book.pubdate }}</p>
            <p><span>ISBN:</span>{{ props.book.isbn13 }}</p>
            <div>
                <span class="category">{{ props.book.category.name ? props.book.category.name : props.book.category
                    }}</span>
                <span class="star-ranking">{{ props.book.customerReviewRank }} / 10</span>
            </div>
            <RouterLink :to="{ name: 'threadCreate', params: { bookId: props.book.id } }">thread 작성</RouterLink>
        </div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread'
import { onMounted, computed } from 'vue'

const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getThreads()
})

const props = defineProps({
    book: Object,
})
</script>

<style scoped></style>