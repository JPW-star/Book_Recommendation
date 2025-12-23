<template>
    <div class="thread-list">
        <ThreadItem v-for="thread in props.threads" :key="thread.id" :thread="thread" />
    </div>
</template>

<script setup>
import ThreadItem from '@/components/Thread/ThreadItem.vue';
const props = defineProps({
    threads: Array,
})
</script>

<style scoped>
.thread-list {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
    margin-top: 20px;
}

@media (max-width: 768px) {
    .thread-list {
        grid-template-columns: 1fr;
    }
}

@media (min-width: 769px) and (max-width: 1024px) {
    .thread-list {
        grid-template-columns: repeat(2, 1fr);
    }
}
</style>