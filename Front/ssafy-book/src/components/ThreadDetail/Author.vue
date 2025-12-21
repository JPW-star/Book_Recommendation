<template>
    <div class="author-box" v-if="book">
        <h3 class="author-name">{{ book.author }}</h3>
        <div class="author-img">
            <!-- <img src="" alt="작가 사진"> -->
        </div>
        <button>FOLLOW</button>
        <button>PROFILE</button>
    </div>
</template>

<script setup>
import { defineProps } from 'vue';

defineProps({
    book: Object,
})
</script>

<style scoped></style>