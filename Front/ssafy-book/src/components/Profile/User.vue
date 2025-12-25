<template>
    <div class="user-card" v-if="user">
        <!-- <div>
            <img src="" alt="">
        </div> -->
        <h2>{{ user.username }}
            <Ranking :user="user" />
        </h2>
        <p>팔로워: {{ user.followers_count }} </p>
        <p>팔로잉: {{ user.followings_count }}</p>
        <p>작성한 스레드 수: {{ user.threads.length }}</p>

        <hr>
        <Badge :user="user"/>
    </div>

</template>

<script setup>
import { defineProps, onMounted, ref } from 'vue';
import axios from 'axios';
import Ranking from '@/components/Profile/Ranking.vue';
import Badge from '@/components/Profile/Badge.vue';

const props = defineProps({
    username: String,
})

const user = ref(null)

onMounted(() => {
    axios({
        method: 'get',
        url: `http://127.0.0.1:8000/api/v1/accounts/profile/${props.username}/`,
    }).then((res) => {
        user.value = res.data
    }).catch(err => console.log(err.response.data))

})


</script>

<style scoped>
.user-card {
    background: white;
    border-radius: 20px;
    padding: 40px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 15px;
    text-align: center;
}

.user-card h2 {
    font-size: 2rem;
    font-weight: 700;
    color: #1a1a1a;
    margin: 0;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    justify-content: center;
}

.user-card p {
    font-size: 1rem;
    color: #666;
    margin: 5px 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

.user-card p:before {
    content: '•';
    color: #667eea;
    font-weight: bold;
    font-size: 1.2rem;
}

@media (max-width: 768px) {
    .user-card {
        padding: 30px 20px;
    }

    .user-card h2 {
        font-size: 1.6rem;
    }

    .rank {
        font-size: 0.8rem;
        padding: 6px 16px;
    }

    .rank::before {
        font-size: 1rem;
        margin-right: 4px;
    }

    .user-card p {
        font-size: 0.9rem;
    }
}
</style>