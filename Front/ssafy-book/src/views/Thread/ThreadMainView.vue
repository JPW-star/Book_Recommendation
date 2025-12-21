<template>
    <div class="thread">
        <div class="thread-header">
            <h2>Thread</h2>
            <ul class="nav-list">
                <li class="nav-item" @click="showThreads('all')">All</li>
                <li class="nav-item" @click="showThreads('followers')">Fllowers</li>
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
import { onMounted, computed, ref } from 'vue';

const threadStore = useThreadStore()
const currentType = ref('all')

onMounted(() => {
    threadStore.getThreads()
})

const showThreads = function (type) {
    currentType.value = type
}

const filteredThreads = computed(() => {
    if (currentType.value === 'all') {
        return threadStore.threads
    }

    if (currentType.value === 'followers') {
        pass
    }
})

</script>

<style scoped></style>