<template>
    <div class="thread-box">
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