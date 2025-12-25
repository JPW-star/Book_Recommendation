<template>
    <div class="profile-view">
        <!-- Background Elements -->
        <div class="profile-bg-elements">
            <div class="bg-circle bg-circle--1"></div>
            <div class="bg-circle bg-circle--2"></div>
            <CherryBlossoms />
        </div>

        <div class="profile-container">
            <div v-if="profileUser" class="user-section">
                <User :username="profileUser" />
            </div>

            <div class="content-section" v-if="userStore.user && userStore.user.username === profileUser">
                <Static />
            </div>
        </div>
    </div>
</template>

<script setup>
import User from '@/components/Profile/User.vue';
import Static from '@/components/Profile/Static.vue';
import CherryBlossoms from '@/components/Profile/CherryBlossoms.vue';
import { useUserStore } from '@/stores/user';
import { useThreadStore } from '@/stores/thread';
import { useAccountStore } from '@/stores/accounts';
import { onMounted, computed, watch } from 'vue';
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
    { immediate: true }
)

const profileUser = computed(() => {
    return route.params.name
})
</script>

<style scoped>
.profile-view {
    min-height: 100vh;
    background: linear-gradient(135deg, #fdfcf8 0%, #f3ede0 100%);
    padding: 120px 20px 60px;
    position: relative;
    overflow-x: hidden;
}

/* Background Elements */
.profile-bg-elements {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 0;
}

.bg-circle {
    position: absolute;
    border-radius: 50%;
    filter: blur(40px);
    opacity: 0.6;
}

.bg-circle--1 {
    width: 500px;
    height: 500px;
    background: #e8dcc6;
    top: -100px;
    right: -100px;
}

.bg-circle--2 {
    width: 400px;
    height: 400px;
    background: #b8d1be;
    bottom: 50px;
    left: -100px;
}

.profile-container {
    max-width: 1000px;
    margin: 0 auto;
    position: relative;
    z-index: 10;
    display: flex;
    flex-direction: column;
    gap: 30px;
    width: 100%;
}

.user-section,
.content-section {
    width: 100%;
    min-width: 0;
}

@media (max-width: 768px) {
    .profile-view {
        padding: 100px 15px 40px;
    }
}
</style>