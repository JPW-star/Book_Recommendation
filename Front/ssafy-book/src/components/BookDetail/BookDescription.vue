<template>
    <div class="book-description" v-if="book">
        <div class="description-header">
            <div class="header-icon">🌿</div>
            <h2 class="description-title">책 소개</h2>
        </div>
        <div class="description-divider"></div>
        <div class="description-content">
            <p class="description-text">{{ props.book.description }}</p>
        </div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread'
import { onMounted } from 'vue'

const threadStore = useThreadStore()

onMounted(() => {
    threadStore.getThreads()
})

const props = defineProps({
    book: Object,
})
</script>

<style scoped>
.book-description {
    word-break: keep-all;
}

/* 헤더 섹션 */
.description-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 20px;
}

.header-icon {
    font-size: 28px;
    filter: drop-shadow(0 2px 4px rgba(74, 124, 90, 0.3));
}

.description-title {
    font-size: 24px;
    font-weight: 700;
    color: #1a2c21;
    margin: 0;
    font-family: 'Playfair Display', serif;
}

/* 구분선 */
.description-divider {
    height: 2px;
    background: linear-gradient(90deg, 
        transparent 0%, 
        rgba(106, 157, 120, 0.2) 20%, 
        rgba(106, 157, 120, 0.4) 50%, 
        rgba(106, 157, 120, 0.2) 80%, 
        transparent 100%);
    margin-bottom: 32px;
    border-radius: 1px;
}

/* 콘텐츠 섹션 */
.description-content {
    position: relative;
}

.description-text {
    font-size: 16px;
    color: #2f4f3a;
    line-height: 1.8;
    margin: 0 0 24px 0;
    text-align: justify;
    word-spacing: 0.1em;
    letter-spacing: 0.02em;
    white-space: pre-wrap;
}

.note-icon {
    font-size: 20px;
}

.note-text {
    font-size: 15px;
    color: #3d6a4b;
    font-weight: 600;
    font-style: italic;
}

/* 반응형 */
@media (max-width: 768px) {
    .description-header {
        gap: 12px;
        margin-bottom: 16px;
    }
    
    .header-icon {
        font-size: 24px;
    }
    
    .description-title {
        font-size: 20px;
    }
    
    .description-divider {
        margin-bottom: 24px;
    }
    
    .description-text {
        font-size: 15px;
        line-height: 1.7;
        margin-bottom: 20px;
    }
    
    .reading-note {
        padding: 12px 16px;
    }
    
    .note-text {
        font-size: 14px;
    }
}

@media (max-width: 480px) {
    .description-header {
        gap: 10px;
        margin-bottom: 12px;
    }
    
    .description-title {
        font-size: 18px;
    }
    
    .description-divider {
        margin-bottom: 20px;
    }
    
    .description-text {
        font-size: 14px;
        line-height: 1.6;
        margin-bottom: 16px;
    }
    
    .reading-note {
        padding: 10px 12px;
    }
    
    .note-text {
        font-size: 13px;
    }
}
</style>