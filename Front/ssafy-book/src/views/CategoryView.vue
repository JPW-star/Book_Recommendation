<template>
    <div class="category-page">
        <div class="container">
            <aside class="sidebar">
                <h2 class="sidebar-title">Categories</h2>
                <CategoryList />
            </aside>

            <main class="books-area">
                <div class="books-header">
                    <h2>Books</h2>
                    <p class="books-count">{{ filteredBooks.length }} titles</p>
                </div>
                <BookList :books="filteredBooks" />
            </main>
        </div>
    </div>
</template>

<script setup>
import BookList from '@/components/Category/BookList.vue';
import CategoryList from '@/components/Category/CategoryList.vue';
import { useBookStore } from '@/stores/book';
import { onMounted, computed } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute()
const bookStore = useBookStore()

onMounted(() => {
    bookStore.getBooks()
})


const filteredBooks = computed(() => {
    const targetCategory = Number(route.query.category)

    if (!targetCategory) {
        return bookStore.books
    }

    return bookStore.books.filter((book) => {
        return book.category === targetCategory
    })
})



</script>

<style scoped>
.category-page {
    background: #f7f7f5;
    padding: 40px 0 80px;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
    display: grid;
    grid-template-columns: 260px 1fr;
    gap: 32px;
}

.sidebar {
    background: #fff;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.06);
    position: sticky;
    top: 100px;
    align-self: start;
}

.sidebar-title {
    margin: 0 0 16px;
    font-size: 18px;
    font-weight: 700;
    color: #2f4f3a;
}

.books-area {
    background: #fff;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.06);
    min-height: 400px;
}

.books-header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 16px;
}

.books-header h2 {
    margin: 0;
    font-size: 22px;
    font-weight: 700;
    color: #1f1f1f;
}

.books-count {
    margin: 0;
    font-size: 14px;
    color: #888;
}

@media (max-width: 1024px) {
    .container {
        grid-template-columns: 1fr;
    }

    .sidebar {
        position: static;
    }
}

@media (max-width: 640px) {
    .container {
        padding: 0 20px;
    }

    .books-area,
    .sidebar {
        padding: 20px;
    }
}
</style>