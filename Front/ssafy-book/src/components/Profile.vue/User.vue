<template>
    <div class="user-card">
        <!-- <div>
            <img src="" alt="">
        </div> -->
        {{ user }}
        <h2>{{ user.username }}</h2>
        <p>팔로워: {{ user.followers_count }} </p>
        <p>팔로잉: {{ user.followings_count }}</p>
        <p>작성한 스레드 수: {{ user.threads.length }}</p>
    </div>
</template>

<script setup>
import { defineProps, ref } from 'vue';
import axios from 'axios';

const props = defineProps({
    user: Object,
})

const user = ref(null)

axios({
    method: 'get',
    url: `http://127.0.0.1:8000//api/v1/accounts/profile/${props.user.username}/`,
}).then((res) => {
    user.value = res.data
}).catch(err => console.log(err.response.data))

</script>

<style scoped></style>