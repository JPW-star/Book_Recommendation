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
    min-width: 300px;
    width: 300px;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 8px 24px rgba(47, 79, 58, 0.08);
    transition: all 0.4s cubic-bezier(0.23, 1, 0.320, 1);
    border: 1px solid rgba(220, 232, 223, 0.5);
    backdrop-filter: blur(10px);
    position: relative;
    overflow: hidden;
}

.book-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #4a7c5a 0%, #6a9d78 50%, #8fb89a 100%);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.book-card:hover::before {
    opacity: 1;
}

.book-card:hover {
    transform: translateY(-12px);
    box-shadow: 0 20px 40px rgba(47, 79, 58, 0.15);
    background: rgba(255, 255, 255, 1);
}

.book {
    text-decoration: none;
    display: block;
}

.book-img {
    width: 100%;
    height: 360px;
    margin-bottom: 20px;
    border-radius: 12px;
    overflow: hidden;
    position: relative;
}

.book-img img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.4s ease;
}

.book-card:hover .book-img img {
    transform: scale(1.05);
}

.book-info {
    text-align: center;
}

.rating {
    position: relative;
    display: inline-block;
    font-size: 18px;
    line-height: 1;
    margin-bottom: 12px;
}

.stars-bg {
    color: #e8dcc6;
}

.stars-fill {
    color: #d4a574;
    position: absolute;
    top: 0;
    left: 0;
    overflow: hidden;
    white-space: nowrap;
}

.book-title {
    font-size: 18px;
    font-weight: 600;
    color: #1a2c21;
    margin: 12px 0 8px;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    line-height: 1.4;
    min-height: 2.8em;
    word-break: keep-all;
}

.book-author {
    font-size: 14px;
    color: #3d6a4b;
    margin-top: 8px;
    opacity: 0.8;
}

form {
    margin-top: 16px;
}

form input[type="submit"] {
    width: 100%;
    padding: 12px 24px;
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    border: none;
    border-radius: 24px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.2);
}

form input[type="submit"]:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(74, 124, 90, 0.3);
}

@media (max-width: 768px) {
    .book-card {
        min-width: 280px;
        width: 280px;
        padding: 20px;
    }
    
    .book-img {
        height: 320px;
    }
    
    .book-title {
        font-size: 16px;
    }
}
</style>