<template>
    <li class="category-item" 
        :class="{ 'category-item--active': isActive }"
        @click="showBookList(category.id)">
        {{ category.name }}
    </li>
</template>

<script setup>
import { defineProps, computed } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter()
const route = useRoute()

const props = defineProps({
    category: Object,
})

const isActive = computed(() => {
    const currentCategory = Number(route.query.category)
    return currentCategory === props.category.id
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
    padding: 16px 20px;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.23, 1, 0.320, 1);
    color: #2f4f3a;
    margin-bottom: 8px;
    font-size: 15px;
    font-weight: 500;
    position: relative;
    background: rgba(220, 232, 223, 0.2);
    border: 1px solid rgba(220, 232, 223, 0.4);
}

.category-item:hover {
    background: rgba(74, 124, 90, 0.1);
    color: #1a2c21;
    transform: translateX(4px);
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.15);
    border-color: rgba(106, 157, 120, 0.3);
}

.category-item:active {
    transform: translateX(2px);
}

/* Active State - Selected Category */
.category-item--active {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: #ffffff;
    border-color: #4a7c5a;
    box-shadow: 0 4px 16px rgba(74, 124, 90, 0.25);
    transform: translateX(4px);
    font-weight: 600;
}

.category-item--active:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    transform: translateX(4px);
    box-shadow: 0 6px 20px rgba(74, 124, 90, 0.3);
}
</style>