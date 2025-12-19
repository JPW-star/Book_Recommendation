<template>
    <div>
        <h2>PopularThreads</h2>
        <ThreadList :threads="bookStore.popularThreads.splice(0, 3)" />
    </div>
</template>

<script setup>
import { onMounted } from 'vue';
import ThreadList from '@/components/Threads/ThreadList.vue';
import { useBookStore } from '@/stores/book';

const bookStore = useBookStore()

onMounted(() => {
    bookStore.loadPopularThreads()
})

</script>

<style scoped></style>