<template>
    <div class="user-card" v-if="user">
        <!-- Edit Button (Visible only to owner) -->
        <RouterLink v-if="userStore.user && userStore.user.username === user.username"
            :to="{ name: 'updateAccount', params: { name: user.username } }" class="edit-profile-btn" title="회원정보 수정">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none"
                stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
            </svg>
            <span class="edit-text">수정</span>
        </RouterLink>

        <h2>{{ user.username }}
            <Ranking :user="user" />
        </h2>
        <p>팔로워: {{ user.followers_count }} </p>
        <p>팔로잉: {{ user.followings_count }}</p>
        <p>작성한 스레드 수: {{ user.threads.length }}</p>

        <hr>
        <Badge :user="user" />
    </div>

</template>

<script setup>
import { defineProps, onMounted, ref } from 'vue';
import axios from 'axios';
import Ranking from '@/components/Profile/Ranking.vue';
import Badge from '@/components/Profile/Badge.vue';
import { useUserStore } from '@/stores/user';

const props = defineProps({
    username: String,
})

const userStore = useUserStore()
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
    background: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 20px 60px rgba(47, 79, 58, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.8);
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 20px;
    position: relative;
    width: 100%;
    box-sizing: border-box;
    overflow: hidden;
    min-width: 0;
}

.edit-profile-btn {
    position: absolute;
    top: 24px;
    right: 24px;
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 16px;
    background: rgba(255, 255, 255, 0.5);
    border: 1px solid #dce8df;
    border-radius: 20px;
    text-decoration: none;
    color: #4a7c5a;
    font-size: 0.9rem;
    font-weight: 500;
    transition: all 0.2s ease;
}

.edit-profile-btn:hover {
    background: #f0f5f1;
    color: #2f4f3a;
    border-color: #6a9d78;
    transform: translateY(-1px);
    box-shadow: 0 2px 8px rgba(47, 79, 58, 0.1);
}

.edit-profile-btn svg {
    width: 16px;
    height: 16px;
}

.user-card h2 {
    font-family: 'Playfair Display', serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: #1a2c21;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 16px;
    flex-wrap: wrap;
    justify-content: center;
}

.user-card p {
    font-size: 1.05rem;
    color: #4a7c5a;
    margin: 4px 0;
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 500;
}

.user-card p:before {
    content: '';
    display: block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #6a9d78;
}

hr {
    border: 0;
    height: 1px;
    background: #e8f5eb;
    width: 100%;
    margin: 20px 0;
}

@media (max-width: 768px) {
    .user-card {
        padding: 32px 24px;
    }

    /* Mobile adjustment for edit button */
    .edit-profile-btn {
        top: 16px;
        right: 16px;
        padding: 6px 12px;
        font-size: 0.8rem;
    }

    .edit-profile-btn .edit-text {
        display: none;
        /* Icon only on mobile if space is tight, or keep it */
    }

    .user-card h2 {
        font-size: 1.8rem;
    }

    .user-card p {
        font-size: 0.95rem;
    }
}
</style>