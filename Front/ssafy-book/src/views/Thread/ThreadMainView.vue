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
import { onMounted, computed, ref } from 'vue';

const threadStore = useThreadStore()
const userStore = useUserStore()
const currentType = ref('all')

onMounted(() => {
    threadStore.getThreads()
    userStore.getUser()
})

const showThreads = function (type) {
    currentType.value = type
}

const filteredThreads = computed(() => {
    if (currentType.value === 'all') {
        return threadStore.threads
    }

    if (currentType.value === 'followers') {
        return threadStore.threads.filter((thread) => {
            const userId = thread.user.id
            const username = thread.user.username
            return
        })

        const me = userStore.user
        if (!me) return []

        // followings may be an array of user ids or array of user objects/usernames
        const followings = me.followings || []

        // normalize to set of ids and usernames for flexible matching
        const followingIds = new Set()
        const followingUsernames = new Set()

        followings.forEach((f) => {
            if (typeof f === 'number') followingIds.add(f)
            else if (typeof f === 'string') followingUsernames.add(f)
            else if (f && typeof f === 'object') {
                if (f.id) followingIds.add(f.id)
                if (f.username) followingUsernames.add(f.username)
            }
        })

        return threadStore.threads.filter((t) => {
            const uid = t.user?.id
            const uname = t.user?.username
            return (uid && followingIds.has(uid)) || (uname && followingUsernames.has(uname))
        })
    }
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

.thread > p {
    text-align: center;
    color: #9ca3af;
    font-size: 1.1rem;
    margin-top: 60px;
}
</style>