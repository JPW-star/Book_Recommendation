<template>
    <div class="container">
        <div class="thread">

            <main class="thread-content">

                <div class="header">
                    <h2>커뮤니티</h2>
                    <p>독서의 순간을 함께 나눠요.</p>
                </div>

                <nav class="nav-section">
                    <ul class="nav-list">
                        <li class="nav-item" :class="{ active: currentType === 'all' }" @click="showThreads('all')">
                            <span class="nav-icon">🌍</span>
                            <span>All</span>
                        </li>
                        <li class="nav-item" :class="{ active: currentType === 'followers' }"
                            @click="showThreads('followers')">
                            <span class="nav-icon">👥</span>
                            <span>Followers</span>
                        </li>
                    </ul>
                    <div class="nav-divider"></div>
                </nav>

                <div class="thread-list" v-if="filteredThreads.length > 0">
                    <ThreadList :threads="filteredThreads" />
                </div>
                <div v-else class="empty-state">
                    <div class="empty-icon">🌿</div>
                    <p class="empty-text">작성된 스레드가 없습니다.</p>
                    <p class="empty-subtext">첫 번째 이야기를 시작해보세요</p>
                </div>
            </main>
        </div>
    </div>
</template>

<script setup>
import ThreadList from '@/components/Thread/ThreadList.vue';
import { useThreadStore } from '@/stores/thread';
import { useUserStore } from '@/stores/user';
import { onMounted, computed, ref, watch } from 'vue';
import { useAccountStore } from '@/stores/accounts';
import router from '@/router';

const accountStore = useAccountStore()
const threadStore = useThreadStore()
const userStore = useUserStore()
const currentType = ref('all')

onMounted(() => {
    if (accountStore.isLogin && accountStore.token) {
        userStore.getUser()
    }
    threadStore.getThreads()
    threadStore.getFollowersThreads()
})

const showThreads = function (type) {
    currentType.value = type
}

const filteredThreads = computed(() => {
    if (currentType.value === 'all') {
        return threadStore.threads
    }

    if (currentType.value === 'followers') {
        return threadStore.followersThreads
    }

    return []
})

// followers 탭 선택 시 로그인 체크 및 데이터 로딩
watch(currentType, (type) => {
    if (type !== 'followers') return

    if (!accountStore.isLogin) {
        alert('팔로우 스레드는 로그인 후 이용 가능합니다.')
        currentType.value = 'all'  // all로 되돌림
        router.push({ name: 'signin' })
        return
    }

    threadStore.getFollowersThreads()

    console.log(filteredThreads.value)
})

</script>

<style scoped>
.container {
    background: linear-gradient(135deg, #f4f7f5 0%, #e8f5eb 50%, #dce8df 100%);
}

.thread {
    max-width: 1440px;
    margin: 0 auto;
    padding: 112px 20px 80px;
    min-height: 100vh;
    position: relative;
    word-break: keep-all;
}

.thread::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 30% 70%, rgba(106, 157, 120, 0.08) 0%, transparent 50%),
        radial-gradient(circle at 70% 30%, rgba(143, 184, 154, 0.08) 0%, transparent 50%);
    pointer-events: none;
}

/* 헤더 섹션 */
.header {
    text-align: center;
    margin-bottom: 48px;
}

.header h2 {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: #1a2c21;
    margin: 0 0 16px;
}

.header p {
    font-size: 1.1rem;
    color: #3d6a4b;
    margin: 0;
    opacity: 0.9;
}

/* 네비게이션 섹션 */
.nav-section {
    position: relative;
}

.nav-list {
    display: flex;
    gap: 8px;
    list-style: none;
    padding: 0;
    margin: 0;
    justify-content: center;
}

.nav-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 16px 24px;
    font-size: 15px;
    font-weight: 600;
    color: #6a9d78;
    cursor: pointer;
    border-radius: 12px;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    background: rgba(220, 232, 223, 0.3);
    border: 1px solid rgba(106, 157, 120, 0.2);
}

.nav-item:hover {
    background: rgba(220, 232, 223, 0.5);
    border-color: rgba(106, 157, 120, 0.4);
    transform: translateY(-1px);
    color: #4a7c5a;
}

.nav-item.active {
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    border-color: #4a7c5a;
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.2);
}

.nav-item.active:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    border-color: #5a8c6a;
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(74, 124, 90, 0.3);
}

.nav-icon {
    font-size: 16px;
}

.nav-divider {
    height: 2px;
    background: linear-gradient(90deg,
            transparent 0%,
            rgba(106, 157, 120, 0.2) 20%,
            rgba(106, 157, 120, 0.4) 50%,
            rgba(106, 157, 120, 0.2) 80%,
            transparent 100%);
    margin-top: 24px;
    border-radius: 1px;
}

/* 콘텐츠 영역 */
.thread-content {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    padding: 32px;
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.1);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(12px);
    position: relative;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    z-index: 2;
}

/* 빈 상태 */
.empty-state {
    text-align: center;
    padding: 80px 20px;
    background: linear-gradient(135deg, rgba(248, 250, 248, 0.9) 0%, rgba(240, 245, 241, 0.9) 100%);
    border-radius: 20px;
    border: 2px dashed rgba(106, 157, 120, 0.3);
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(12px);
    margin-top: 20px;
}

.empty-state::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 30% 30%, rgba(220, 232, 223, 0.2) 0%, transparent 50%),
        radial-gradient(circle at 70% 70%, rgba(184, 209, 190, 0.2) 0%, transparent 50%);
    pointer-events: none;
    animation: gentle-glow 4s ease-in-out infinite alternate;
}

@keyframes gentle-glow {
    0% {
        opacity: 0.5;
    }

    100% {
        opacity: 1;
    }
}

.empty-icon {
    font-size: 56px;
    margin-bottom: 20px;
    filter: drop-shadow(0 2px 8px rgba(74, 124, 90, 0.2));
    position: relative;
    z-index: 1;
}

.empty-text {
    font-size: 20px;
    color: #3d6a4b;
    font-weight: 600;
    margin: 0 0 12px 0;
    position: relative;
    z-index: 1;
}

.empty-subtext {
    font-size: 16px;
    color: #6a9d78;
    font-weight: 500;
    margin: 0;
    font-style: italic;
    position: relative;
    z-index: 1;
}

/* 반응형 */
@media (max-width: 1024px) {
    .thread {
        padding: 112px 16px 60px;
    }

    .thread-header {
        padding: 24px;
        margin-bottom: 24px;
    }

    .header-icon {
        font-size: 28px;
    }

    .thread-header h2 {
        font-size: 24px;
    }

    .thread-list {
        padding: 24px;
    }
}

@media (max-width: 768px) {
    .thread {
        padding: 112px 12px 50px;
    }

    .header-section {
        flex-direction: column;
        gap: 16px;
        align-items: stretch;
        margin-bottom: 20px;
    }

    .title-area {
        justify-content: center;
    }

    .search-btn {
        align-self: center;
        padding: 10px 16px;
        font-size: 13px;
    }

    .nav-list {
        justify-content: center;
        gap: 4px;
    }

    .nav-item {
        padding: 12px 16px;
        font-size: 14px;
    }

    .thread-header,
    .thread-list {
        padding: 20px;
        border-radius: 16px;
    }

    .empty-state {
        padding: 60px 16px;
    }

    .empty-icon {
        font-size: 48px;
    }

    .empty-text {
        font-size: 18px;
    }

    .empty-subtext {
        font-size: 15px;
    }
}

@media (max-width: 480px) {
    .thread {
        padding: 112px 8px 40px;
    }

    .thread-header h2 {
        font-size: 20px;
    }

    .nav-item {
        padding: 10px 12px;
        font-size: 13px;
        gap: 6px;
    }

    .empty-state {
        padding: 40px 12px;
    }

    .empty-icon {
        font-size: 40px;
        margin-bottom: 16px;
    }

    .empty-text {
        font-size: 16px;
    }

    .empty-subtext {
        font-size: 14px;
    }
}
</style>