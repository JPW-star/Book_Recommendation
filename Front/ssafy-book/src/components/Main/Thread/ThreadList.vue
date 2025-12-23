<template>
    <div>
        <h2>Thread</h2>

        <div class="thread-list" v-if="threadStore.topThreads.length > 0">
            <ThreadItem v-for="thread in threadStore.topThreads.slice(0, 4)" :key="thread.id" :thread="thread" />
        </div>

        <p v-else>작성된 thread가 없습니다.</p>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread';
import ThreadItem from '@/components/Main/Thread/ThreadItem.vue';
import { onMounted } from 'vue';

const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getTopThreads()
})


</script>

<style scoped>
h2 {
    max-width: 1440px;
    margin: 0 auto 24px;
    padding: 0 40px;
    font-size: 28px;
    font-weight: 700;
    color: #2a2a2a;
}

.thread-list {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 24px;
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
    min-height: 380px; /* keeps blanks visible when < 3 */
}

@media (max-width: 960px) {
    .thread-list {
        grid-template-columns: 1fr;
        min-height: 0;
    }
}
</style>