<template>
    <li class="category-item" @click="showBookList(category.id)">{{ category.name }}</li>
</template>

<script setup>
import { defineProps } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter()

defineProps({
    category: Object,
})

const showBookList = function (categoryId) {
    router.push({
        name: 'category',
        query: { category: categoryId }
    })
}
</script>

<style scoped>
.category-item {
    list-style: none;
    padding: 12px 14px;
    border-radius: 10px;
    cursor: pointer;
    transition: background-color 160ms ease, color 160ms ease, transform 120ms ease;
    color: #1f1f1f;
}

.category-item:hover {
    background: rgba(47, 79, 58, 0.08);
    color: #2f4f3a;
    transform: translateX(2px);
}
</style>