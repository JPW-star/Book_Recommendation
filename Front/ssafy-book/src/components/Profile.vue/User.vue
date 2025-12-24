<template>
    <div class="user-card" v-if="user">
        <!-- <div>
            <img src="" alt="">
        </div> -->
        <h2>{{ user.username }} <span class="rank">{{ user.rank }}</span></h2>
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

.rank {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 8px 20px;
    font-size: 0.9rem;
    font-weight: 700;
    background: linear-gradient(135deg, #ffd700 0%, #ffed4e 50%, #ffd700 100%);
    color: #8b4513;
    border-radius: 20px;
    box-shadow: 0 4px 15px rgba(255, 215, 0, 0.4),
                inset 0 1px 0 rgba(255, 255, 255, 0.5),
                inset 0 -1px 0 rgba(0, 0, 0, 0.1);
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
    border: 2px solid #ffed4e;
    position: relative;
    overflow: hidden;
    animation: rankShine 3s ease-in-out infinite;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

.rank::before {
    content: '👑';
    margin-right: 6px;
    font-size: 1.1rem;
    animation: crownBounce 2s ease-in-out infinite;
}

.rank::after {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: linear-gradient(
        45deg,
        transparent,
        rgba(255, 255, 255, 0.3),
        transparent
    );
    transform: rotate(45deg);
    animation: rankGlitter 3s linear infinite;
}

@keyframes rankShine {
    0%, 100% {
        box-shadow: 0 4px 15px rgba(255, 215, 0, 0.4),
                    inset 0 1px 0 rgba(255, 255, 255, 0.5),
                    inset 0 -1px 0 rgba(0, 0, 0, 0.1);
    }
    50% {
        box-shadow: 0 6px 25px rgba(255, 215, 0, 0.6),
                    inset 0 1px 0 rgba(255, 255, 255, 0.7),
                    inset 0 -1px 0 rgba(0, 0, 0, 0.1);
    }
}

@keyframes rankGlitter {
    0% {
        left: -50%;
    }
    100% {
        left: 150%;
    }
}

@keyframes crownBounce {
    0%, 100% {
        transform: translateY(0);
    }
    50% {
        transform: translateY(-3px);
    }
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