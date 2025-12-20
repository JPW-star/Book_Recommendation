<template>
    <RouterLink :to="{ name: 'bookDetail', params: { id: props.book.id } }" class="book">
        <div class="book-card">
            <div class="book-img">
                <img :src="props.book.cover" alt="도서 이미지">
            </div>
            <div class="book-info">
                <div class="rating">
                    <div class="stars-bg">★★★★★</div>
                    <div class="stars-fill" :style="{ width: starRates }">★★★★★</div>
                </div>
                <h3 class="book-title">{{ props.book.title }}</h3>
                <p class="book-author">{{ props.book.author }}</p>
                <button class="liked-btn">좋아요</button>
            </div>
        </div>
    </RouterLink>

</template>

<script setup>
import { defineProps, computed } from 'vue';

const props = defineProps({
    book: Object,
})

const starRates = computed(() => {
    const fiveStarScore = props.book?.customerReviewRank / 2
    const halfStarScore = Math.round(fiveStarScore * 2) / 2
    return `${(halfStarScore / 5) * 100}%`
})
</script>

<style scoped>
.rating {
    position: relative;
    display: inline-block;
    font-size: 20px;
    line-height: 1;
}

.stars-bg {
    color: #ddd;
}

.stars-fill {
    color: #f4b400;
    position: absolute;
    top: 0;
    left: 0;
    overflow: hidden;
    white-space: nowrap;
}
</style>