<template>
    <div>
        <!-- <RouterLink :to="{ name: 'threadDetail', params: { threadId: props.thread.id, bookId: props.thread.book.id } }"> -->
            <h2>{{ props.thread.title }} - {{ createdAt }}</h2>
        <!-- </RouterLink> -->
    </div>
</template>

<script setup>
import { defineProps, computed } from 'vue';

const props = defineProps({
    thread: Object,
})

const createdAt = computed(() => {
    return props.thread?.created_at?.slice(0, 10)
})
</script>

<style scoped></style>