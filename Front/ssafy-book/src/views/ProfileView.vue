<template>
    <div v-if="userStore.user">
        <User :user="userStore.user" />
        <Thread />
    </div>
</template>

<script setup>
import Thread from '@/components/Profile.vue/Thread.vue';
import User from '@/components/Profile.vue/User.vue';
import { useUserStore } from '@/stores/user';
import { onMounted } from 'vue';

const userStore = useUserStore()

onMounted(() => {
    userStore.getUser()
})
</script>

<style scoped></style>