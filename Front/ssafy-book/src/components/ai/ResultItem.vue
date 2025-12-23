<template>
    <div class="result-card">
        <RouterLink :to="{name: 'bookDetail', params: { id: result.id }}">
        <div class="book-cover">
            <img v-if="result.cover" :src="result.cover" :alt="result.title" />
            <div v-else class="no-cover">📚</div>
        </div>
        
        <div class="book-info">
            <h3 class="book-title">{{ result.title }}</h3>
            <p class="book-author">{{ result.author }}</p>
            
            <div class="recommendation-section">
                <div class="recommendation-label">
                    <span class="ai-icon">🤖</span>
                    <span>AI 추천 이유</span>
                </div>
                <p class="recommendation-reason">{{ result.recommend_reason || '이 책을 추천드립니다.' }}</p>
            </div>
            
            <div class="book-meta">
                <span class="meta-item">
                    <span class="meta-label">출판사:</span> {{ result.publisher }}
                </span>
                <span class="meta-item" v-if="result.pubdate">
                    <span class="meta-label">출간일:</span> {{ formatDate(result.pubdate) }}
                </span>
            </div>
        </div>
        </RouterLink>
    </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
    result: {
        type: Object,
        required: true
    }
});

const formatDate = (dateString) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' });
};
</script>

<style scoped>
.result-card {
    display: flex;
    gap: 20px;
    padding: 24px;
    margin-bottom: 24px;
    background: white;
    border-radius: 16px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    transition: all 0.3s ease;
    border: 2px solid transparent;
}

.result-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
    border-color: #3498db;
}

.book-cover {
    flex-shrink: 0;
    width: 140px;
    height: 200px;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.book-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.no-cover {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    font-size: 4rem;
}

.book-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.book-title {
    margin: 0;
    font-size: 1.5rem;
    font-weight: 700;
    color: #2c3e50;
    line-height: 1.4;
}

.book-author {
    margin: 0;
    font-size: 1.1rem;
    color: #3498db;
    font-weight: 600;
}

.recommendation-section {
    margin-top: 8px;
    padding: 16px;
    background: linear-gradient(135deg, #e8f4fd 0%, #f0f8ff 100%);
    border-radius: 12px;
    border-left: 4px solid #3498db;
}

.recommendation-label {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    font-weight: 600;
    color: #2c3e50;
    font-size: 0.95rem;
}

.ai-icon {
    font-size: 1.2rem;
}

.recommendation-reason {
    margin: 0;
    color: #34495e;
    line-height: 1.7;
    font-size: 1rem;
}

.book-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    margin-top: auto;
    padding-top: 12px;
    border-top: 1px solid #e0e0e0;
}

.meta-item {
    font-size: 0.9rem;
    color: #7f8c8d;
}

.meta-label {
    font-weight: 600;
    color: #95a5a6;
}

@media (max-width: 768px) {
    .result-card {
        flex-direction: column;
        padding: 16px;
    }
    
    .book-cover {
        width: 100%;
        max-width: 200px;
        height: 280px;
        margin: 0 auto;
    }
    
    .book-title {
        font-size: 1.3rem;
        text-align: center;
    }
    
    .book-author {
        text-align: center;
    }
}
</style>