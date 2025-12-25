<template>
    <div class="user-box" v-if="thread">
        <h1>여기</h1>
        <div class="profile-content">
            <div class="avatar-section">
                <div class="avatar-container">
                    <div class="user-img">
                        {{ randomIcon }}
                    </div>
                    <div class="avatar-decoration"></div>
                </div>
                <h3 class="user-name">{{ thread.user.username }}</h3>
                <div v-if="userProfile && userProfile.rank" class="user-rank">
                    <span class="rank-crown">👑</span>
                    <span class="rank-text">{{ userProfile.rank }}</span>
                </div>
            </div>
            
            <div class="action-section">
                <button 
                    v-if="userStore.user?.username !== thread?.user?.username"
                    class="follow-btn" 
                    :class="{ 'following': isFollowing }"
                    @click.prevent="follow(thread.user.id, thread.user.username)"
                >
                    <span class="btn-icon">{{ isFollowing ? '💚' : '🤍' }}</span>
                    <span class="btn-text">
                        <div v-if="isFollowing">팔로우 취소</div>
                        <div v-else>팔로우</div>
                    </span>
                </button>
                
                <RouterLink 
                    :to="{ name: 'profile', params: { name: thread.user.username } }" 
                    class="profile-link"
                >
                    <span class="link-icon">👤</span>
                    <span>PROFILE</span>
                </RouterLink>
            </div>
        </div>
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
const userProfile = ref(null)

const { thread } = defineProps({
    thread: Object,
})

const icons = ['🐣', '📎', '🌱', '📖']

const randomIcon = ref('')

// 컴포넌트 로드될 때 한 번 랜덤 선택
onMounted(() => {
    const index = Math.floor(Math.random() * icons.length)
    randomIcon.value = icons[index]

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
        userProfile.value = res.data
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
    position: relative;
    word-break: keep-all;
}

.user-box h1 {
    display: none;
}

.profile-content {
    display: flex;
    flex-direction: column;
    gap: 24px;
    padding: 4px;
}

/* 아바타 섹션 */
.avatar-section {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
    text-align: center;
}

.avatar-container {
    position: relative;
    display: inline-block;
}

.user-img {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.8) 0%, rgba(184, 209, 190, 0.8) 100%);
    border: 3px solid rgba(106, 157, 120, 0.4);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
    position: relative;
    overflow: hidden;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    box-shadow: 0 8px 20px rgba(74, 124, 90, 0.15);
}

.user-img::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 30% 30%, rgba(255, 255, 255, 0.3) 0%, transparent 60%);
    pointer-events: none;
}

.user-img:hover {
    transform: scale(1.05) rotate(2deg);
    border-color: rgba(106, 157, 120, 0.6);
    box-shadow: 0 12px 28px rgba(74, 124, 90, 0.2);
}

.avatar-decoration {
    position: absolute;
    top: -2px;
    right: -2px;
    width: 24px;
    height: 24px;
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    border-radius: 50%;
    border: 2px solid white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.3);
    animation: gentle-pulse 2s ease-in-out infinite;
}

.avatar-decoration::after {
    content: '🌱';
    filter: drop-shadow(0 1px 2px rgba(0,0,0,0.2));
}

@keyframes gentle-pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.1); }
}

.user-name {
    font-size: 20px;
    font-weight: 700;
    color: #1a2c21;
    margin: 0;
    font-family: 'Playfair Display', serif;
    text-shadow: 0 2px 4px rgba(74, 124, 90, 0.1);
    letter-spacing: -0.3px;
    transition: color 0.3s ease;
}

.user-name:hover {
    color: #4a7c5a;
}

.user-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.6) 0%, rgba(184, 209, 190, 0.6) 100%);
    border-radius: 16px;
    border: 1px solid rgba(106, 157, 120, 0.3);
    backdrop-filter: blur(5px);
}

.badge-icon {
    font-size: 12px;
}

.badge-text {
    font-size: 12px;
    font-weight: 600;
    color: #3d6a4b;
    letter-spacing: 0.5px;
}

/* 유저 랭킹 */
.user-rank {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 8px 20px;
    font-size: 14px;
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
    gap: 6px;
    margin: 4px 0;
}

.rank-crown {
    font-size: 16px;
    animation: crownBounce 2s ease-in-out infinite;
}

.rank-text {
    font-size: 13px;
    font-weight: 700;
}

.user-rank::after {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: linear-gradient(45deg,
            transparent,
            rgba(255, 255, 255, 0.3),
            transparent);
    transform: rotate(45deg);
    animation: rankGlitter 3s linear infinite;
}

@keyframes rankShine {

    0%,
    100% {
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

    0%,
    100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-3px);
    }
}

/* 액션 섹션 */
.action-section {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.follow-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 12px 20px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.8) 0%, rgba(184, 209, 190, 0.8) 100%);
    color: #3d6a4b;
    border: 2px solid rgba(106, 157, 120, 0.3);
    border-radius: 24px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    position: relative;
    overflow: hidden;
}

.follow-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent);
    transition: left 0.6s;
}

.follow-btn:hover::before {
    left: 100%;
}

.follow-btn:hover {
    background: linear-gradient(135deg, rgba(220, 232, 223, 1) 0%, rgba(184, 209, 190, 1) 100%);
    border-color: rgba(106, 157, 120, 0.5);
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(106, 157, 120, 0.2);
}

.follow-btn.following {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    border-color: #4a7c5a;
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.2);
}

.follow-btn.following:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    border-color: #5a8c6a;
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(74, 124, 90, 0.3);
}

.btn-icon {
    font-size: 16px;
    transition: transform 0.3s ease;
}

.follow-btn:hover .btn-icon {
    transform: scale(1.2);
}

.btn-text {
    font-size: 13px;
    letter-spacing: 0.3px;
}

.profile-link {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 10px 18px;
    background: transparent;
    color: #4a7c5a;
    border: 2px solid rgba(106, 157, 120, 0.4);
    border-radius: 20px;
    text-decoration: none;
    font-size: 13px;
    font-weight: 600;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    letter-spacing: 0.5px;
    position: relative;
    overflow: hidden;
}

.profile-link::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(135deg, rgba(74, 124, 90, 0.1) 0%, rgba(106, 157, 120, 0.1) 100%);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.profile-link:hover {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    border-color: #4a7c5a;
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(74, 124, 90, 0.2);
}

.profile-link:hover::before {
    opacity: 1;
}

.link-icon {
    font-size: 14px;
    transition: transform 0.3s ease;
}

.profile-link:hover .link-icon {
    transform: scale(1.1);
}

/* 반응형 */
@media (max-width: 768px) {
    .profile-content {
        gap: 20px;
        padding: 2px;
    }
    
    .avatar-section {
        gap: 12px;
    }
    
    .user-img {
        width: 70px;
        height: 70px;
        font-size: 28px;
        border-width: 2px;
    }
    
    .avatar-decoration {
        width: 20px;
        height: 20px;
        font-size: 9px;
    }
    
    .user-name {
        font-size: 18px;
    }
    
    .user-rank {
        padding: 6px 16px;
        font-size: 12px;
    }
    
    .rank-crown {
        font-size: 14px;
    }
    
    .rank-text {
        font-size: 11px;
    }
    
    .follow-btn {
        padding: 10px 16px;
        font-size: 13px;
    }
    
    .profile-link {
        padding: 8px 14px;
        font-size: 12px;
    }
}

@media (max-width: 480px) {
    .profile-content {
        gap: 16px;
    }
    
    .user-img {
        width: 60px;
        height: 60px;
        font-size: 24px;
    }
    
    .avatar-decoration {
        width: 18px;
        height: 18px;
        font-size: 8px;
    }
    
    .user-name {
        font-size: 16px;
    }
    
    .user-rank {
        padding: 5px 12px;
        font-size: 11px;
    }
    
    .rank-crown {
        font-size: 12px;
    }
    
    .rank-text {
        font-size: 10px;
    }
    
    .badge-text {
        font-size: 11px;
    }
    
    .follow-btn {
        padding: 8px 14px;
        font-size: 12px;
    }
    
    .profile-link {
        padding: 7px 12px;
        font-size: 11px;
    }
}
</style>