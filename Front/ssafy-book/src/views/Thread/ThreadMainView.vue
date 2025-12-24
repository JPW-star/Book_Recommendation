<template>
    <div class="thread">
        <div class="thread-header">
            <h2>Thread</h2>
            <ul class="nav-list">
                <li class="nav-item" @click="showThreads('all')">All</li>
                <li class="nav-item" @click="showThreads('followers')">Followers</li>
            </ul>
            <button>search</button>
        </div>

        <div class="thread-list" v-if="filteredThreads.length > 0">
            <ThreadList :threads="filteredThreads" />
        </div>
        <p v-else>작성된 스레드가 없습니다.</p>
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
.thread {
    max-width: 1200px;
    margin: 0 auto;
    padding: 40px 20px;
}

.thread-header {
    margin-bottom: 40px;
}

.thread-header h2 {
    font-size: 2rem;
    font-weight: 600;
    color: #1a1a1a;
    margin-bottom: 20px;
}

.nav-list {
    display: flex;
    gap: 30px;
    list-style: none;
    padding: 0;
    margin: 20px 0;
    border-bottom: 2px solid #e5e7eb;
}

.nav-item {
    padding: 10px 5px;
    font-size: 1rem;
    font-weight: 500;
    color: #6b7280;
    cursor: pointer;
    transition: all 0.3s;
    border-bottom: 3px solid transparent;
    margin-bottom: -2px;
}

.nav-item:hover {
    color: #5b6fef;
    border-bottom-color: #5b6fef;
}

.thread-header button {
    padding: 10px 20px;
    background: #5b6fef;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 500;
    cursor: pointer;
    transition: background 0.3s;
}

.thread-header button:hover {
    background: #4a5dd8;
}

.thread-list {
    margin-top: 30px;
}

.thread>p {
    text-align: center;
    color: #9ca3af;
    font-size: 1.1rem;
    margin-top: 60px;
}
</style>