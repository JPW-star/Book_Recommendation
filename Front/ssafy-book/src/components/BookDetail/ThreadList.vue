<template>
    <div class="thread">
        <h1>thread</h1>
        <div v-if="threads.legnth > 0">
            <ThreadItem v-for="thread in threads" :key="thread.id" :thread="thread" />
        </div>
        <div v-else>작성된 thread가 없습니다.</div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread'
import { onMounted, computed } from 'vue'
import ThreadItem from '@/components/BookDetail/ThreadItem.vue'

const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getThreads()
})

const props = defineProps({
    book: Object,
})

const threads = computed(() => {
    return threadStore.threads.filter((thread) => {
        return thread.book.id === props.book.id
    }).slice(0, 5)
})
</script>

<style scoped></style>