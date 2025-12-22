<template>
    <div class="thread-box">
        <RouterLink :to="{ name: 'threadDetail', params: { bookId: thread.book.id, threadId: thread.id } }">
            <div class="info">
                <h2>{{ thread.title }}</h2>
                <p>{{ thread.user.username }}</p>
            </div>

            <div class="create-date">
                <p>{{ thread.created_at }}</p>
            </div>
        </RouterLink>
    </div>
</template>

<script setup>
defineProps({
    thread: Object
})
</script>

<style scoped></style>