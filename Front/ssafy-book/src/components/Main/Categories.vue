<template>
    <div>
        <h2>카테고리</h2>
        <ul v-if="bookStore.categories">
            <li v-for="category in bookStore.categories" :key="category.id" @click="goToCategoryPage(category.id)">
                {{ category.name }}
            </li>
        </ul>
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';
import { useRouter } from 'vue-router';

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

<style scoped></style>