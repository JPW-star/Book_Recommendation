<template>
    <div>
        <h1>ThreadDetailView</h1>
        <ThreadDetail :thread="thread" />
    </div>
</template>

<script setup>
import ThreadDetail from '@/components/Threads/ThreadDetail.vue';
import { useBookStore } from '@/stores/book';
import { onMounted, computed } from 'vue';
import { useRoute } from 'vue-router';

const bookStore = useBookStore()
const route = useRoute()

onMounted(() => {
    bookStore.loadThreads()
})

const thread = computed(() => {
    return bookStore.threads.find((thread) => {
        return thread.pk === Number(route.params.threadId)
    })
})

</script>

<style scoped></style>