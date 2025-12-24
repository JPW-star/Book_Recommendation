<template>
    <div class="profile-view">
        <div class="profile-container">
            <div v-if="profileUser" class="user-section">
                <User :username="profileUser" />
                <div class="btns">
                    <RouterLink :to="{ name: 'updateAccount', params: { name: profileUser } }">회원정보 수정</RouterLink>
                    <RouterLink :to="{ name: 'deleteAccount', params: { name: profileUser } }">회원탈퇴</RouterLink>
                </div>
            </div>

            <div class="content-section">
                <div v-if="userStore.user && userStore.user.username === profileUser">
                    <Static />
                </div>
            </div>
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

<style scoped>
.profile-view {
    min-height: 100vh;
    background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
    padding: 40px 20px;
}

.profile-container {
    max-width: 1200px;
    margin: 0 auto;
}

.user-section {
    margin-bottom: 30px;
}

.content-section {
    width: 100%;
}

@media (max-width: 768px) {
    .profile-view {
        padding: 20px 10px;
    }
}
</style>