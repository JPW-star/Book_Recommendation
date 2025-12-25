<template>
    <div v-if="comment" class="comment-item">
        <div class="comment-content">
            <div class="comment-text">{{ comment.content }}</div>
        </div>
        
        <div class="comment-footer">
            <div class="comment-meta">
                <div class="user-info">
                    <span class="user-icon">👤</span>
                    <span class="username">{{ comment.user.username }}</span>
                </div>
                <div class="divider">|</div>
                <div class="date-info">
                    <span class="date-icon">📅</span>
                    <span class="created-date">{{ createdAt }}</span>
                </div>
            </div>
            
            <div class="comment-actions">
                <form @submit.prevent="deleteComment(comment.id)" class="delete-form">
                    <input type="submit" value="delete" class="delete-btn">
                </form>
            </div>
        </div>
    </div>
</template>

<script setup>
import { useThreadStore } from '@/stores/thread';
import { computed, defineProps } from 'vue';
import { useUserStore } from '@/stores/user';

const threadStore = useThreadStore()
const userStore = useUserStore()

const props = defineProps({
    comment: Object,
})



const deleteComment = function (commentId) {
    if (userStore.user.username !== props.comment.user.username) {
        window.alert('자기 자신의 댓글만 삭제할 수 있습니다.')
        return
    }
    threadStore.deleteComment(commentId)
}

const createdAt = computed(() => {
    return props.comment.created_at.slice(0, 10)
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

.comment-item {
    position: relative;
    background: linear-gradient(135deg, 
        rgba(255, 255, 255, 0.8) 0%, 
        rgba(248, 253, 249, 0.6) 100%);
    border-radius: 16px;
    border: 1px solid rgba(106, 157, 120, 0.15);
    padding: 20px;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 20px rgba(74, 124, 90, 0.08);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    overflow: hidden;
    margin-bottom: 16px;
}

.comment-item::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 4px;
    height: 100%;
    background: linear-gradient(135deg, var(--garden-primary) 0%, var(--garden-light) 100%);
    opacity: 0.7;
}

.comment-item:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(74, 124, 90, 0.12);
    border-color: rgba(106, 157, 120, 0.25);
}

.comment-content {
    margin-bottom: 16px;
}

.comment-text {
    font-size: 15px;
    color: var(--garden-text);
    line-height: 1.7;
    margin: 0;
    word-break: break-word;
    white-space: pre-wrap;
    letter-spacing: 0.1px;
}

.comment-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    padding-top: 16px;
    border-top: 1px solid rgba(106, 157, 120, 0.1);
}

.comment-meta {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;
}

.user-info {
    display: flex;
    align-items: center;
    gap: 6px;
}

.user-icon {
    font-size: 14px;
    filter: drop-shadow(0 1px 2px rgba(74, 124, 90, 0.2));
}

.username {
    font-size: 14px;
    font-weight: 600;
    color: var(--garden-primary);
    letter-spacing: 0.2px;
}

.divider {
    color: rgba(106, 157, 120, 0.4);
    font-size: 12px;
}

.date-info {
    display: flex;
    align-items: center;
    gap: 6px;
}

.date-icon {
    font-size: 12px;
    opacity: 0.7;
}

.created-date {
    font-size: 13px;
    color: var(--garden-text-light);
    opacity: 0.8;
}

.comment-actions {
    flex-shrink: 0;
}

.delete-form {
    margin: 0;
}

.delete-btn {
    padding: 6px 16px;
    background: linear-gradient(135deg, 
        rgba(220, 232, 223, 0.6) 0%, 
        rgba(184, 209, 190, 0.6) 100%);
    color: #d73a49;
    border: 1px solid rgba(215, 58, 73, 0.2);
    border-radius: 12px;
    cursor: pointer;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.3px;
    text-transform: uppercase;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    backdrop-filter: blur(5px);
}

.delete-btn:hover {
    background: linear-gradient(135deg, #d73a49 0%, #cb2431 100%);
    color: white;
    border-color: #d73a49;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(215, 58, 73, 0.25);
}

.delete-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(215, 58, 73, 0.2);
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .comment-item {
        padding: 16px;
        margin-bottom: 12px;
    }
    
    .comment-text {
        font-size: 14px;
        line-height: 1.6;
    }
    
    .comment-footer {
        flex-direction: column;
        align-items: stretch;
        gap: 12px;
        padding-top: 12px;
    }
    
    .comment-meta {
        justify-content: center;
    }
    
    .comment-actions {
        display: flex;
        justify-content: center;
    }
    
    .username {
        font-size: 13px;
    }
    
    .created-date {
        font-size: 12px;
    }
}

@media (max-width: 480px) {
    .comment-item {
        padding: 14px;
    }
    
    .comment-text {
        font-size: 13px;
    }
    
    .comment-footer {
        gap: 10px;
        padding-top: 10px;
    }
    
    .comment-meta {
        gap: 8px;
        font-size: 12px;
    }
    
    .delete-btn {
        padding: 5px 12px;
        font-size: 11px;
    }
}
</style>