<template>
    <div v-if="profileUser">
        <User :username="profileUser" />
        <Thread />
    </div>
</template>

<script setup>
import Thread from '@/components/Profile.vue/Thread.vue';
import User from '@/components/Profile.vue/User.vue';
import { useUserStore } from '@/stores/user';
import { useThreadStore } from '@/stores/thread';
import { onMounted, computed, watch, ref } from 'vue';
import { useRoute } from 'vue-router';

const userStore = useUserStore()
const threadStore = useThreadStore()
const route = useRoute()

onMounted(() => {
    threadStore.getMyThreads()
})

const profileUser = computed(() => {
    return route.params.name
})
</script>

<style scoped></style>