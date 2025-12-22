<template>
    <div class="book-card">
        <RouterLink :to="{ name: 'bookDetail', params: { id: props.book.id } }" class="book">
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
            </div>
        </RouterLink>

    </div>

</template>

<script setup>
import { defineProps, computed } from 'vue';
import { useUserStore } from '@/stores/user';

const userStore = useUserStore()

const props = defineProps({
    book: Object,
})

const starRates = computed(() => {
    const fiveStarScore = props.book?.customerReviewRank / 2
    const halfStarScore = Math.round(fiveStarScore * 2) / 2
    return `${(halfStarScore / 5) * 100}%`
})

const likeBooks = function (book) {
    userStore.likeBooks(book)
}
</script>

<style scoped>
.book-card {
    min-width: 260px;
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    transition: transform 240ms ease, box-shadow 240ms ease;
}

.book-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.15);
}

.book {
    text-decoration: none;
    display: block;
}

.book-img {
    width: 100%;
    height: 320px;
    margin-bottom: 16px;
    border-radius: 8px;
    overflow: hidden;
}

.book-img img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.book-info {
    text-align: center;
}

.rating {
    position: relative;
    display: inline-block;
    font-size: 16px;
    line-height: 1;
    margin-bottom: 10px;
}

.stars-bg {
    color: #e0e0e0;
}

.stars-fill {
    color: #f4b400;
    position: absolute;
    top: 0;
    left: 0;
    overflow: hidden;
    white-space: nowrap;
}

.book-title {
    font-size: 16px;
    font-weight: 600;
    color: #1b1b1b;
    margin: 8px 0;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    line-height: 1.4;
}

.book-author {
    font-size: 14px;
    color: #888;
    margin-top: 4px;
}

form {
    margin-top: 16px;
}

form input[type="submit"] {
    width: 100%;
    padding: 10px 20px;
    background: #d4a574;
    color: #fff;
    border: none;
    border-radius: 20px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 200ms ease;
}

form input[type="submit"]:hover {
    background: #c49563;
    box-shadow: 0 4px 12px rgba(212, 165, 116, 0.3);
}
</style>