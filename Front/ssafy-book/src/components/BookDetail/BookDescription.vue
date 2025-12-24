<template>
    <div class="book-description" v-if="book">
        <h2>책 소개</h2>
        {{ props.book.description }}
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

<style scoped>
.book-description {
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

.book-description h2 {
    font-size: 1.5rem;
    font-weight: 700;
    color: #333;
    margin: 0;
    padding-bottom: 1rem;
    border-bottom: 2px solid #43a047;
}

.book-description {
    font-size: 1rem;
    color: #444;
    line-height: 1.8;
    white-space: pre-wrap;
    word-break: break-word;
}
</style>