<template>
    <div>
        <h1>ThreadListView</h1>
        <!-- 이후 도서 분류에 따라 필터링 할 수 있는 기능 제공 -->
        <ThreadList :threads="bookStore.threads"/>
    </div>
</template>

<script setup>
import ThreadList from '@/components/Threads/ThreadList.vue';
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';

const bookStore = useBookStore()

onMounted(() => {
    bookStore.loadThreads()
})
</script>

<style scoped></style>