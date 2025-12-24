<template>
    <div class="thread-box" v-if="thread">
        <form v-if="thread" @submit.prevent="likeThread(thread)">
            <input type="submit" :value="thread.is_liked ? '좋아요 취소' : '좋아요'">
        </form>

        <h3 class="thread-title">{{ thread.title }}</h3>
        <p class="thread-user">by. {{ thread.user.username }}</p>

        <p class="thread-content">{{ thread.content }}</p>
    </div>
</template>

<script setup>
import { useUserStore } from '@/stores/user';

const userStore = useUserStore()

defineProps({
    thread: Object,
})

const likeThread = function (thread) {
    userStore.likeThread(thread)
}
</script>

<style scoped>
.thread-box {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
}

form {
    display: flex;
    justify-content: flex-end;
}

input[type="submit"] {
    padding: 0.6rem 1.5rem;
    background-color: white;
    color: #43a047;
    border: 2px solid #43a047;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.9rem;
    font-weight: 500;
    transition: all 0.2s;
}

input[type="submit"]:hover {
    background-color: #43a047;
    color: white;
}

.thread-title {
    font-size: 1.8rem;
    font-weight: 700;
    color: #333;
    margin: 0;
    line-height: 1.4;
}

.thread-user {
    font-size: 0.95rem;
    color: #666;
    margin: 0;
    font-style: italic;
}

.thread-content {
    font-size: 1rem;
    color: #444;
    line-height: 1.8;
    margin: 0;
    white-space: pre-wrap;
    word-break: break-word;
}
</style>