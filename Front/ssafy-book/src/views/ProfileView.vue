<template>
    <div>
        <div v-if="profileUser">
            <User :username="profileUser" />
        </div>

        <div v-if="userStore.user && userStore.user.username === profileUser">
            <Static />
        </div>

        <div v-else>
            <Thread :username="profileUser" />
        </div>


    </div>
</template>

<script setup>
import Thread from '@/components/Profile.vue/Thread.vue';
import User from '@/components/Profile.vue/User.vue';
import Static from '@/components/Profile.vue/Static.vue';
import { useUserStore } from '@/stores/user';
import { useThreadStore } from '@/stores/thread';
import { useAccountStore } from '@/stores/accounts';
import { onMounted, computed, watch, ref } from 'vue';
import { useRoute } from 'vue-router';

const userStore = useUserStore()
const threadStore = useThreadStore()
const accountStore = useAccountStore()
const route = useRoute()

onMounted(() => {
    if (!accountStore.isLogin) { return }
    userStore.getUser()
})

watch(
    () => userStore.user,
    (user) => {
        if (!accountStore.isLogin || !accountStore.token || !user || !user.username) {
            return
        }

        if (route.params.name === user.username) {
            threadStore.getMyThreads()
        }
    },
    { immediate: true } // user가 변경될 때만 실행
)

const profileUser = computed(() => {
    return route.params.name
})
</script>

<style scoped></style>