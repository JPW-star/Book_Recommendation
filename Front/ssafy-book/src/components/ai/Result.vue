<template>
    <div v-if="results" class="box">
        <ResultItem v-for="(result, index) in results" :key="index" :result="result" />
    </div>
</template>

<script setup>
import { useAIstore } from '@/stores/ai';
import { computed } from 'vue';
import ResultItem from './ResultItem.vue';

const AIstore = useAIstore();

const results = computed(() => {
    return AIstore.aiResponse;
})
</script>

<style scoped>
    .box{
        padding: 20px;
    }
</style>