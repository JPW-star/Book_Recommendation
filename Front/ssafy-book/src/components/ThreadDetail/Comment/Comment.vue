<template>
    <div v-if="thread && book">
        <h2>comments</h2>
        <CommentCreate :threadId="thread.id" :bookId="book.id" />
        <CommentItem />
    </div>
</template>

<script setup>
import CommentCreate from '@/components/ThreadDetail/Comment/CommentCreate.vue';
import CommentItem from '@/components/ThreadDetail/Comment/CommentItem.vue';
import { defineProps } from 'vue';

defineProps({
    thread: Object,
    book: Object,
})

</script>

<style scoped></style>