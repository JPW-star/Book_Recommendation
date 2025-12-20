<template>
    <div>
        <h2>Thread</h2>

        <div class="thread-list" v-if="threadStore.topThreads.length > 0">
            <ThreadItem v-for="thread in threadStore.topThreads" :key="thread.id" :thread="thread" />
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

<style scoped></style>