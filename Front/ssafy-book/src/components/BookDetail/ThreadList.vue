<template>
    <div class="thread">
        <h1>thread</h1>
        <p v-if="filteredThread.length > 0">총 {{ filteredThread.length }}개의 thread가 있습니다.</p>
        <hr>
        <div v-if="filteredThread.length > 0">
            <ThreadItem v-for="thread in filteredThread" :key="thread.id" :thread="thread" />
        </div>
        <div v-else>작성된 thread가 없습니다.</div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread'
import { onMounted, computed } from 'vue'
import ThreadItem from '@/components/BookDetail/ThreadItem.vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getThreads()
})

defineProps({
    book: Object,
})

const filteredThread = computed(() => {
    return threadStore.threads.filter((thread) => {
        return thread.book.id === Number(route.params.id)
    })
})
</script>

<style scoped></style>