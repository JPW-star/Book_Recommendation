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

.btns {
    display: flex;
    gap: 15px;
    margin-top: 20px;
    justify-content: center;
}

.btns a {
    padding: 12px 28px;
    border-radius: 12px;
    font-size: 0.95rem;
    font-weight: 600;
    text-decoration: none;
    transition: all 0.3s ease;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.btns a:first-child {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.btns a:first-child:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.btns a:last-child {
    background: white;
    color: #dc3545;
    border: 2px solid #dc3545;
}

.btns a:last-child:hover {
    background: #dc3545;
    color: white;
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(220, 53, 69, 0.3);
}

.content-section {
    width: 100%;
}

@media (max-width: 768px) {
    .profile-view {
        padding: 20px 10px;
    }

    .btns {
        flex-direction: column;
        gap: 10px;
    }

    .btns a {
        width: 100%;
        text-align: center;
    }
}
</style>