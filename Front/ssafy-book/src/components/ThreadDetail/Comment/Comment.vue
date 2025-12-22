<template>
    <div v-if="thread && book">
        <h2>comments</h2>
        <CommentCreate :threadId="thread.id" :bookId="book.id" />
        <div v-if="threadStore.comments">
            <CommentItem v-for="comment in threadStore.comments" :key="comment.id" :comment="comment" />
        </div>
    </div>
</template>

<script setup>
import CommentCreate from '@/components/ThreadDetail/Comment/CommentCreate.vue';
import CommentItem from '@/components/ThreadDetail/Comment/CommentItem.vue';
import { defineProps, onMounted } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useRoute } from 'vue-router';

const threadStore = useThreadStore()
const route = useRoute()

onMounted(() => {
    threadStore.getComments(route.params.threadId)
})

defineProps({
    thread: Object,
    book: Object,
})

</script>

<style scoped></style>