<template>
    <div class="user-card" v-if="user">
        <!-- <div>
            <img src="" alt="">
        </div> -->
        <h2>{{ user.username }}</h2>
        <p>팔로워: {{ user.followers_count }} </p>
        <p>팔로잉: {{ user.followings_count }}</p>
        <p>작성한 스레드 수: {{ user.threads.length }}</p>
    </div>

</template>

<script setup>
import { defineProps, onMounted, ref } from 'vue';
import axios from 'axios';

const props = defineProps({
    username: String,
})

const user = ref(null)

onMounted(() => {
    axios({
        method: 'get',
        url: `http://127.0.0.1:8000/api/v1/accounts/profile/${props.username}/`,
    }).then((res) => {
        console.log(res.data)
        user.value = res.data
    }).catch(err => console.log(err.response.data))

})


</script>

<style scoped></style>