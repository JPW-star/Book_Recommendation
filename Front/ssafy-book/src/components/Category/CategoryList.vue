<template>
    <div>
        <ul v-if="bookStore.categories" class="category-list">
            <CategoryItem v-for="category in bookStore.categories" :key="category.id" :category="category" />
        </ul>
    </div>
</template>

<script setup>
import CategoryItem from '@/components/Category/CategoryItem.vue'
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';

const bookStore = useBookStore()

onMounted(() => {
    bookStore.getCategories()
})


</script>

<style scoped></style>