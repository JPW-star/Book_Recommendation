<template>
    <div v-if="thread && book" class="comments-container">
        <div class="comments-header">
            <span class="header-icon">💬</span>
            <h2 class="comments-title">comments</h2>
        </div>
        
        <div class="comment-form-section">
            <CommentCreate :threadId="thread.id" :bookId="book.id" />
        </div>
        
        <div v-if="threadStore.comments" class="comments-list">
            <CommentItem v-for="comment in threadStore.comments" :key="comment.id" :comment="comment" />
        </div>
    </div>
</template>

<script setup>
import CommentCreate from '@/components/ThreadDetail/Comment/CommentCreate.vue';
import CommentItem from '@/components/ThreadDetail/Comment/CommentItem.vue';
import { defineProps, onMounted } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useRoute } from 'vue-router';

const threadStore = useThreadStore()
const route = useRoute()

onMounted(() => {
    threadStore.getComments(route.params.threadId)
})

defineProps({
    thread: Object,
    book: Object,
})

</script>

<style scoped>
:root {
    --garden-primary: #4a7c5a;
    --garden-secondary: #6a9d78;
    --garden-light: #8fb89a;
    --garden-soft: #dce8df;
    --garden-text: #1a2c21;
    --garden-text-light: #3d6a4b;
}

.comments-container {
    position: relative;
    width: 100%;
}

.comments-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 32px;
    padding: 20px 0;
    border-bottom: 2px solid rgba(106, 157, 120, 0.1);
    position: relative;
}

.header-icon {
    font-size: 24px;
    filter: drop-shadow(0 2px 4px rgba(74, 124, 90, 0.2));
}

.comments-title {
    font-size: 28px;
    font-weight: 700;
    color: var(--garden-text);
    margin: 0;
    font-family: 'Playfair Display', serif;
    letter-spacing: -0.5px;
    text-shadow: 0 2px 4px rgba(26, 44, 33, 0.1);
}

.header-decoration {
    flex: 1;
    height: 2px;
    background: linear-gradient(90deg, 
        rgba(106, 157, 120, 0.3) 0%, 
        rgba(143, 184, 154, 0.2) 50%, 
        transparent 100%);
    border-radius: 1px;
}

.comment-form-section {
    margin-bottom: 36px;
}

.comments-list {
    display: flex;
    flex-direction: column;
    gap: 24px;
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .comments-container {
        margin-top: 32px;
    }
    
    .comments-header {
        margin-bottom: 24px;
        padding: 16px 0;
        gap: 12px;
    }
    
    .header-icon {
        font-size: 20px;
    }
    
    .comments-title {
        font-size: 24px;
    }
    
    .comment-form-section {
        margin-bottom: 28px;
    }
    
    .comments-list {
        gap: 20px;
    }
}

@media (max-width: 480px) {
    .comments-container {
        margin-top: 24px;
    }
    
    .comments-header {
        margin-bottom: 20px;
        padding: 12px 0;
    }
    
    .comments-title {
        font-size: 20px;
    }
    
    .comment-form-section {
        margin-bottom: 24px;
    }
}
</style>