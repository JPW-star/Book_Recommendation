<template>
    <div class="thread-card">
        {{ props.thread.book }}
        <RouterLink :to="{ name: 'threadDetail', params: { threadId: props.thread.id, bookId: props.thread.book.id } }">
            <div class="thread-cover">
                <div class="thread-img">
                    <img :src="props.thread.book.cover" alt="도서 이미지">
                </div>
                <span>{{ props.thread.book.category }}</span>
            </div>

            <div class="thread-info">
                <h2>{{ props.thread.title }}</h2>
                <p>{{ props.thread.content }}</p>
                <div class="user-info">
                    <p class="username">{{ props.thread.user.username }}</p>
                    <p class="username">{{ createdAt }}</p>
                </div>
            </div>

        </RouterLink>
    </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
    thread: Object
})

const createdAt = computed(() => {
    return props.thread.created_at.slice(0, 10)
})
</script>

<style scoped></style>