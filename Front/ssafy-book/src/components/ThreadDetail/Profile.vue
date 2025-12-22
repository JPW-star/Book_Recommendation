<template>
    <div class="author-box" v-if="thread">
        <h3 class="author-name">{{ thread.user.username }}</h3>
        <div class="author-img">
            <!-- <img src="" alt="작가 사진"> -->
        </div>
        <button @click.prevent="follow(thread.user.id)">
            <div v-if="isFollowing">팔로우 취소</div>
            <div v-else>팔로우</div>
        </button>
        <RouterLink :to="{ name: 'profile', params: { name: thread.user.username } }">PROFILE</RouterLink>
    </div>
</template>

<script setup>
import { defineProps, onMounted, ref } from 'vue';
import axios from 'axios';
import { useAccountStore } from '@/stores/accounts';
import { useUserStore } from '@/stores/user';

const accountStore = useAccountStore()
const userStore = useUserStore()

const isFollowing = ref(false)

onMounted(() => {
    userStore.getUser()
})

defineProps({
    thread: Object,
})

const follow = function (userId) {
    axios({
        method: 'post',
        url: `http://127.0.0.1:8000/api/v1/accounts/${userId}/follow/`,
        headers: {
            Authorization: `Token ${accountStore.token}`,
        },
    }).then((res) =>
        isFollowing.value = res.data.followed
    ).catch(err => console.log(err.response.data))

}
</script>

<style scoped></style>