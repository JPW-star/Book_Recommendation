<template>
    <RouterLink :to="{ name: 'threadDetail', params: { bookId: props.thread.book.id, threadId: props.thread.id } }">
        <div class="thread-card">
            <div class="book-cover">
                <div class="overlay">
                    <p class="thread-content">{{ props.thread.content }}</p>
                </div>
            </div> <!-- .book-cover end -->

            <div class="info">
                <img :src="props.thread.book.cover" alt="책 표지">

                <div class="text">
                    <h3 class="thread-title">{{ props.thread.title }}</h3>
                    <p class="thread-user">{{ props.thread.user.username }}</p>
                    <p class="thread-date">{{ createdDate }}</p>
                </div>
            </div> <!-- .info end -->
        </div>
    </RouterLink>
</template>

<script setup>
import { defineProps, computed } from 'vue'

const props = defineProps({
    thread: Object,
})

const createdDate = computed(() => {
    return props.thread.created_at.slice(0, 10)
})
</script>

<style scoped>
.book-cover {
    background-image: url(props.thread.book.cover);
}
</style>