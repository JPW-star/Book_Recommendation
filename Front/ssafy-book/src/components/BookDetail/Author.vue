<template>
    <div class="author">
        <h2>작가 소개</h2>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread'

import { onMounted } from 'vue'

const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getThreads()
})

const props = defineProps({
    book: Object,
})
</script>

<style scoped></style>