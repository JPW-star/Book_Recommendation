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

<style scoped></style>