<template>
    <div class="categories-wrapper">
        <div class="container">
            <div class="header">
                <h2>Featured Categories</h2>
                <RouterLink :to="{ name: 'category' }" class="view-all">
                    All Categories →
                </RouterLink>
            </div>
            <ul class="category-grid" v-if="bookStore.categories">
                <li v-for="category in bookStore.categories.slice(0, 5)" :key="category.id" 
                    @click="goToCategoryPage(category.id)"
                    class="category-card">
                    <div class="icon-wrapper">
                        <span class="icon">📚</span>
                    </div>
                    <h3>{{ category.name }}</h3>
                    <p class="shop-now">Shop Now</p>
                </li>
            </ul>
        </div>
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';
import { useRouter, RouterLink } from 'vue-router';

const bookStore = useBookStore()
const router = useRouter()

onMounted(() => {
    bookStore.getCategories()
})

const goToCategoryPage = function (categoryId) {
    router.push({
        name: 'category',
        query: { category: categoryId }
    })
}
</script>

<style scoped>
.categories-wrapper {
    padding: 60px 0;
    background: #fff;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
}

.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 32px;
}

.header h2 {
    font-size: 36px;
    font-weight: 700;
    color: #666;
    margin: 0;
}

.view-all {
    font-size: 15px;
    color: #999;
    text-decoration: none;
    display: flex;
    align-items: center;
    gap: 6px;
    transition: color 200ms ease;
}

.view-all:hover {
    color: #666;
}

.category-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
    list-style: none;
    padding: 0;
    margin: 0;
}

.category-card {
    background: linear-gradient(135deg, #f5f0ff 0%, #fef5f8 100%);
    border-radius: 16px;
    padding: 40px 24px;
    text-align: center;
    cursor: pointer;
    transition: all 280ms ease;
}

.category-card:nth-child(1) {
    background: linear-gradient(135deg, #f5f0ff 0%, #fef5f8 100%);
}

.category-card:nth-child(2) {
    background: linear-gradient(135deg, #fff8ed 0%, #fef5e7 100%);
}

.category-card:nth-child(3) {
    background: linear-gradient(135deg, #fff0f0 0%, #ffe8e8 100%);
}

.category-card:nth-child(4) {
    background: linear-gradient(135deg, #e8f8f8 0%, #e0f5f5 100%);
}

.category-card:nth-child(5) {
    background: linear-gradient(135deg, #fff0f5 0%, #ffe8f0 100%);
}

.category-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
}

.icon-wrapper {
    width: 64px;
    height: 64px;
    margin: 0 auto 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.7);
    border-radius: 12px;
}

.icon {
    font-size: 32px;
}

.category-card h3 {
    font-size: 18px;
    font-weight: 600;
    color: #4a4a4a;
    margin: 0 0 8px;
}

.shop-now {
    font-size: 13px;
    color: #999;
    margin: 0;
}

@media (max-width: 768px) {
    .category-grid {
        grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
        gap: 16px;
    }

    .category-card {
        padding: 32px 16px;
    }

    .header h2 {
        font-size: 28px;
    }
}
</style>