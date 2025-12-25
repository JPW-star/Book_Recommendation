<template>
    <div>
        <BadgeItem v-for="badge in user.user_badges" :key="badge.id" :badge="badge" />
    </div>
</template>

<script setup>
import { defineProps } from 'vue';
import BadgeItem from './BadgeItem.vue';

defineProps({
    user: Object,
})

</script>

<style scoped></style>