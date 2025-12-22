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

<style scoped></style>