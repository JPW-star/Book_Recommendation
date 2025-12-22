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
    userStore.getUser()
})

const fetchProfile = function (username) {
    axios({
        method: 'get',
        url: `http://127.0.0.1:8000/api/v1/accounts/profile/${username}/`,
        headers: {
            Authorization: `Token ${accountStore.token}`,
        },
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

<style scoped></style>