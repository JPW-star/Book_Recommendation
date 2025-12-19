<template>
    <div v-if="props.threads.length !== 0">
        <ThreadListItem :threads="props.threads" />
    </div>
    <div v-else>
        <p>현재 작성된 threads가 없습니다.</p>
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import ThreadListItem from './ThreadListItem.vue';
import { onMounted } from 'vue';

const bookStore = useBookStore()

const props = defineProps({
    threads: Array,
})


onMounted(() => {
    bookStore.loadPopularThreads()
})
</script>

<style scoped></style>