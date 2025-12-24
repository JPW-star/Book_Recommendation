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

<style scoped>
.book-detail {
    display: grid;
    grid-template-columns: 220px 1fr;
    gap: 2rem;
    align-items: start;
}

.book-cover {
    width: 100%;
    max-width: 220px;
    aspect-ratio: 3/4;
    overflow: hidden;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.book-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.book-info {
    display: flex;
    flex-direction: column;
    gap: 0.8rem;
}

.book-info h2 {
    font-size: 1.8rem;
    font-weight: 700;
    color: #333;
    margin: 0;
    line-height: 1.4;
}

.book-info p {
    font-size: 0.95rem;
    color: #666;
    margin: 0;
    line-height: 1.6;
}

.book-info p:first-child {
    font-size: 0.9rem;
    color: #43a047;
    font-weight: 500;
}

.book-info p span {
    font-weight: 600;
    color: #555;
    margin-right: 0.5rem;
}

.book-info > div {
    display: flex;
    gap: 1rem;
    align-items: center;
    margin-top: 0.5rem;
}

.category {
    padding: 0.4rem 0.8rem;
    background-color: #e8f5e9;
    color: #2e7d32;
    border-radius: 4px;
    font-size: 0.85rem;
    font-weight: 500;
}

.star-ranking {
    padding: 0.4rem 0.8rem;
    background-color: #fff3e0;
    color: #f57c00;
    border-radius: 4px;
    font-size: 0.85rem;
    font-weight: 600;
}

.book-info a {
    display: inline-block;
    padding: 0.7rem 1.5rem;
    background-color: #43a047;
    color: white;
    text-decoration: none;
    border-radius: 6px;
    font-size: 0.95rem;
    font-weight: 500;
    text-align: center;
    margin-top: 0.5rem;
    transition: background-color 0.2s;
    max-width: 200px;
}

.book-info a:hover {
    background-color: #2e7d32;
}

@media (max-width: 768px) {
    .book-detail {
        grid-template-columns: 1fr;
        text-align: center;
    }

    .book-cover {
        margin: 0 auto;
    }

    .book-info a {
        max-width: 100%;
    }
}
</style>