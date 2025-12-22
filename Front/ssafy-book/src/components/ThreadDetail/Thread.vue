<template>
    <div class="thread-box" v-if="thread">
        <h3 class="thread-title">{{ thread.title }}</h3>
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