<template>
    <div class="container">
        <h1>AI 결과</h1>
        <div v-if="results">
            <ResultItem v-for="(result, index) in results" :key="index" :result="result" />
        </div>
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

<style scoped></style>