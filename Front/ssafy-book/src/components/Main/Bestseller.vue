<template>
    <div class="bestseller-wrapper">
        <div class="container">
            <h1>Best seller</h1>
            <div class="bottom" v-if="bookStore.topBooks.length > 1">
                <BestsellerItem v-for="book in bookStore.topBooks" :key="book.id" :book="book" />
            </div>
        </div>
    </div>
</template>

<script setup>
import { onMounted, computed } from 'vue';
import { useBookStore } from '@/stores/book';
import { useUserStore } from '@/stores/user';
import BestsellerItem from '@/components/Main/BestsellerItem.vue';

const bookStore = useBookStore()
const userStore = useUserStore()

onMounted(() => {
    bookStore.getTopBooks()
})

const starRates = computed(() => {
    const fiveStarScore = firstBook?.value.customerReviewRank / 2
    const halfStarScore = Math.round(fiveStarScore * 2) / 2
    return `${(halfStarScore / 5) * 100}%`
})

const likeBooks = function (book) {

    userStore.likeBooks(book)
}


</script>

<style scoped>
/* Wrapper */
.bestseller-wrapper {
    background: #f9f5ef;
    padding: 60px 0;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
}

/* Top Section */
.top {
    background: #fff;
    border-radius: 24px;
    padding: 48px;
    margin-bottom: 48px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 60px;
    align-items: center;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

/* Title Section */
.title h2 {
    font-size: 56px;
    font-weight: 800;
    color: #1b1b1b;
    margin: 0 0 12px;
    line-height: 1.1;
}

.title p {
    font-size: 16px;
    color: #888;
    margin: 0 0 28px;
}

/* Book Display */
.book {
    position: relative;
}

.book-cover {
    width: 100%;
    max-width: 340px;
    margin: 0 auto;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
    border-radius: 8px;
    overflow: hidden;
    transform: rotate(-2deg);
    transition: transform 320ms ease;
}

.book-cover:hover {
    transform: rotate(0deg) translateY(-8px);
}

.book-cover img {
    width: 100%;
    height: auto;
    display: block;
}

.book-info {
    margin-top: 24px;
    text-align: center;
}

/* Rating Stars */
.rating {
    position: relative;
    display: inline-block;
    font-size: 18px;
    line-height: 1;
    margin-bottom: 12px;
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
    font-size: 22px;
    font-weight: 700;
    color: #1b1b1b;
    margin: 8px 0;
}

.book-author {
    font-size: 15px;
    color: #666;
    margin: 4px 0;
}

.book-pub {
    font-size: 13px;
    color: #999;
    margin-top: 4px;
}

/* Like Button */
form {
    text-align: center;
    margin-top: 20px;
}

form input[type="submit"] {
    padding: 10px 32px;
    background: #d4a574;
    color: #fff;
    border: none;
    border-radius: 24px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 200ms ease;
}

form input[type="submit"]:hover {
    background: #c49563;
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(212, 165, 116, 0.3);
}

/* Bottom Section - Recent Bestsellers */
.bottom-section {
    position: relative;
}

.section-label {
    font-size: 18px;
    font-weight: 700;
    color: #1b1b1b;
    margin-bottom: 24px;
    writing-mode: vertical-rl;
    text-orientation: mixed;
    position: absolute;
    left: -20px;
    top: 50%;
    transform: translateY(-50%);
}

.bottom {
    display: flex;
    gap: 24px;
    overflow-x: auto;
    padding: 32px 0;
    scroll-behavior: smooth;
}

.bottom::-webkit-scrollbar {
    height: 8px;
}

.bottom::-webkit-scrollbar-track {
    background: #f0f0f0;
    border-radius: 4px;
}

.bottom::-webkit-scrollbar-thumb {
    background: #d4a574;
    border-radius: 4px;
}

/* Responsive */
@media (max-width: 960px) {
    .top {
        grid-template-columns: 1fr;
        gap: 32px;
        padding: 32px;
    }

    .title h2 {
        font-size: 42px;
    }

    .book-cover {
        max-width: 280px;
    }

    .section-label {
        writing-mode: horizontal-tb;
        position: static;
        transform: none;
        margin-bottom: 16px;
    }
}
</style>