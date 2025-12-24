<template>
    <div class="user-box" v-if="thread">
        <h1>여기</h1>
        <h3 class="user-name">{{ thread.user.username }}</h3>
        <div class="user-img">
            <!-- <img src="" alt="작가 사진"> -->
        </div>
        <button @click.prevent="follow(thread.user.id, thread.user.username)">
            <div v-if="isFollowing">팔로우 취소</div>
            <div v-else>팔로우</div>
        </button>
        <RouterLink :to="{ name: 'profile', params: { name: thread.user.username } }">PROFILE</RouterLink>
    </div>
</template>

<script setup>
import { defineProps, onMounted, ref, watch } from 'vue';
import axios from 'axios';
import { useAccountStore } from '@/stores/accounts';
import { useUserStore } from '@/stores/user';

const accountStore = useAccountStore()
const userStore = useUserStore()

const isFollowing = ref(false)

const { thread } = defineProps({
    thread: Object,
})

onMounted(() => {
    if (accountStore.isLogin && accountStore.token) {
        userStore.getUser()
    }
})

const fetchProfile = function (username) {
    const headers = {}

    if (accountStore.isLogin && accountStore.token) {
        headers.Authorization = `Token ${accountStore.token}`
    }

    axios({
        method: 'get',
        url: `http://127.0.0.1:8000/api/v1/accounts/profile/${username}/`,
        headers,
    }).then((res) => {
        isFollowing.value = res.data.is_following
    }).catch((err) => {
        console.log(err.response.data)
    })
}

watch(
    () => thread?.user?.username,
    (username) => {
        if (username) {
            fetchProfile(username)
        }
    },
    { immediate: true }
)



const follow = function (userId, username) {
    if (!accountStore.isLogin || !accountStore.token) {
        window.alert('로그인이 필요합니다.')
        return
    }

    if (userStore.user.username === username) {
        window.alert('자기 자신은 팔로우할 수 없습니다.')
        return
    }

    axios({
        method: 'post',
        url: `http://127.0.0.1:8000/api/v1/accounts/${userId}/follow/`,
        headers: {
            Authorization: `Token ${accountStore.token}`,
        },
    }).then((res) => {
        isFollowing.value = res.data.followed
        fetchProfile(username)
    }).catch(err => console.log(err.response.data))

}
</script>

<style scoped>
.user-box {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
    padding: 1rem;
}

.user-box h1 {
    display: none;
}

.user-name {
    font-size: 1.3rem;
    font-weight: 600;
    color: #333;
    margin: 0;
}

.user-img {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background-color: #e8f5e9;
    border: 3px solid #43a047;
}

button {
    padding: 0.5rem 1.2rem;
    background-color: #43a047;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.9rem;
    transition: background-color 0.2s;
}

button:hover {
    background-color: #2e7d32;
}

a {
    padding: 0.5rem 1.2rem;
    background-color: #f5f5f5;
    color: #43a047;
    border: 1px solid #43a047;
    border-radius: 6px;
    text-decoration: none;
    font-size: 0.9rem;
    font-weight: 500;
    transition: all 0.2s;
}

a:hover {
    background-color: #43a047;
    color: white;
}
</style>