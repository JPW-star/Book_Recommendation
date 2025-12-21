<template>
    <ThreadItem v-for="thread in props.threads" :key="thread.id" :thread="thread" />
</template>

<script setup>
import ThreadItem from '@/components/Thread/ThreadItem.vue';
const props = defineProps({
    threads: Array,
})
</script>

<style scoped></style>