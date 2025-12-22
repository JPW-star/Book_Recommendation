<template>
    <div class="comment-form">
        <form @submit.prevent="createComment">
            <textarea id="" v-model="content" placeholder="Enter Comment..."></textarea>
            <input type="submit" value="submit">
        </form>
    </div>
</template>

<script setup>
import { ref } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { defineProps } from 'vue';

const props = defineProps({
    threadId: Number,
    bookId: Number,
})

const content = ref('')
const threadStore = useThreadStore()

const createComment = function () {
    const payload = {
        content: content.value,
        threadId: props.threadId,
        bookId: props.bookId,
    }
    threadStore.createComment(payload)
    content.value = ""
}
</script>

<style scoped></style>