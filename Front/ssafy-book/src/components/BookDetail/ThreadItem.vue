<template>
    <div class="thread-box">
        <div class="img">
            <div class="book-cover">{{ thread.book.cover }}</div>
        </div>

        <div class="info">
            <h2>{{ thread.title }}</h2>
            <p>{{ thread.user.username }}</p>
        </div>

        <div class="create-date">
            <p>{{ thread.created_at }}</p>
        </div>
    </div>
</template>

<script setup>
defineProps({
    thread: Object
})
</script>

<style scoped></style>