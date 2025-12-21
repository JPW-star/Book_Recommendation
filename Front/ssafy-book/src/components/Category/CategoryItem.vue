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

<style scoped></style>