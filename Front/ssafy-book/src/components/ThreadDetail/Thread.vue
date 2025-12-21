<template>
    <div class="thread-box" v-if="thread">
        <h1 class="thread-title">{{ thread.title }}</h1>
        <p class="thread-user">by. {{ thread.user.username }}</p>

        <p class="thread-content">{{ thread.content }}</p>
    </div>
</template>

<script setup>
defineProps({
    thread: Object
})
</script>

<style scoped></style>