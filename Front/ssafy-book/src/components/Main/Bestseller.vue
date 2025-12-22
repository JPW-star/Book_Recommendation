<template>
    <div>
        <!-- top -->
        <div class="top">
            <div class="title">
                <h2>Bestseller</h2>
                <p>어떤 걸 기준으로...</p>
            </div>

            <div class="book">
                <RouterLink :to="{ name: 'bookDetail', params: { id: firstBook.id } }" class="book" v-if="firstBook">
                    <div class="book-cover">
                        <img :src="firstBook.cover" alt="도서 이미지">
                    </div>

                    <div class="book-info">
                        <div class="rating">
                            <div class="stars-bg">★★★★★</div>
                            <div class="stars-fill" :style="{ width: starRates }">★★★★★</div>
                        </div>
                        <h3 class="book-title">{{ firstBook.title }}</h3>
                        <p class="book-author">{{ firstBook.author }}</p>
                        <p class="book-pub">{{ firstBook.publisher }} | {{ firstBook.pubdate }}</p>
                        <!-- <p class="book-description">{{ firstBook.description }}</p> -->
                    </div>
                </RouterLink>

                <form @submit.prevent="likeBooks(firstBook.id)">
                    <input type="submit" value="좋아요">
                </form>
            </div>

        </div>

        <!-- bottom -->
        <div class="bottom" v-if="restBooks">
            <BestsellerItem v-for="book in restBooks" :key="book.id" :book="book" />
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
    // bookStore.getTopBooks()
    bookStore.getBooks()
})

const firstBook = computed(() => {
    // return bookStore.topBooks[0]
    return bookStore.books[0]
})

const restBooks = computed(() => {
    // return bookStore.topBooks.slice(1)
    return bookStore.books.slice(1, 4)
})

const starRates = computed(() => {
    const fiveStarScore = firstBook?.value.customerReviewRank / 2
    const halfStarScore = Math.round(fiveStarScore * 2) / 2
    return `${(halfStarScore / 5) * 100}%`
})

const likeBooks = function (bookId) {
    const payload = {
        bookId: bookId
    }
    userStore.likeBooks(payload)
}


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