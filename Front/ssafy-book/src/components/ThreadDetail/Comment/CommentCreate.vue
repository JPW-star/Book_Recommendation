<template>
    <div class="comment-form">
        <div class="form-header">
            <span class="form-icon">✍️</span>
            <span class="form-title">새 댓글 작성</span>
        </div>
        <form @submit.prevent="createComment" class="comment-form-inner">
            <div class="textarea-wrapper">
                <textarea 
                    id="" 
                    v-model.trim="content" 
                    placeholder="Enter Comment..."
                    class="comment-textarea"
                ></textarea>
            </div>
            <div class="submit-wrapper">
                <input type="submit" value="submit" class="submit-btn">
            </div>
        </form>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { defineProps } from 'vue';
import { useUserStore } from '@/stores/user';
import { onBeforeRouteLeave } from 'vue-router';

const userStore = useUserStore()
const props = defineProps({
    threadId: Number,
    bookId: Number,
})

const content = ref('')
const threadStore = useThreadStore()

onMounted(() => {
    userStore.getUser()
})

const createComment = function () {
    if (!userStore.user) {
        window.alert('로그인이 필요합니다.')
        return
    }

    if (content.value.trim() === "") {
        window.alert('댓글 내용을 입력해주세요.')
        return
    }
    const payload = {
        content: content.value,
        threadId: props.threadId,
        bookId: props.bookId,
    }
    threadStore.createComment(payload)
    content.value = ""
}

onBeforeRouteLeave(() => {
    if (content.value.trim().length > 0) {
        const leave = window.confirm('작성 중인 댓글이 있습니다. 정말 나가시겠습니까?')
        if (!leave) {
            return false
        }
    }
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

.comment-form {
    position: relative;
    background: linear-gradient(135deg, 
        rgba(248, 253, 249, 0.8) 0%, 
        rgba(232, 245, 234, 0.6) 100%);
    border-radius: 20px;
    border: 1px solid rgba(106, 157, 120, 0.2);
    padding: 24px;
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 32px rgba(74, 124, 90, 0.08);
    overflow: hidden;
}

.comment-form::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 20% 20%, rgba(220, 232, 223, 0.3) 0%, transparent 60%);
    pointer-events: none;
}

.form-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
    position: relative;
    z-index: 1;
}

.form-icon {
    font-size: 18px;
    filter: drop-shadow(0 1px 2px rgba(74, 124, 90, 0.2));
}

.form-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--garden-text);
    letter-spacing: 0.2px;
}

.comment-form-inner {
    position: relative;
    z-index: 1;
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.textarea-wrapper {
    position: relative;
}

.comment-textarea {
    width: 100%;
    min-height: 120px;
    padding: 16px 20px;
    border: 2px solid rgba(106, 157, 120, 0.2);
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.7);
    color: var(--garden-text);
    font-size: 15px;
    font-family: inherit;
    line-height: 1.6;
    resize: vertical;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    backdrop-filter: blur(5px);
    box-sizing: border-box;
}

.comment-textarea::placeholder {
    color: rgba(61, 106, 75, 0.6);
    font-style: italic;
}

.comment-textarea:focus {
    outline: none;
    border-color: var(--garden-secondary);
    background: rgba(255, 255, 255, 0.9);
    box-shadow: 0 0 0 4px rgba(106, 157, 120, 0.1);
    transform: translateY(-2px);
}

.submit-wrapper {
    display: flex;
    justify-content: flex-end;
}

.submit-btn {
    position: relative;
    padding: 12px 28px;
    background: linear-gradient(135deg, var(--garden-primary) 0%, var(--garden-secondary) 100%);
    color: black;
    border: none;
    border-radius: 20px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    box-shadow: 0 6px 20px rgba(74, 124, 90, 0.25);
    overflow: hidden;
}

.submit-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
    transition: left 0.6s;
}

.submit-btn:hover::before {
    left: 100%;
}

.submit-btn:hover {
    background: linear-gradient(135deg, var(--garden-secondary) 0%, var(--garden-light) 100%);
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(74, 124, 90, 0.35);
}

.submit-btn:active {
    transform: translateY(0);
    box-shadow: 0 4px 16px rgba(74, 124, 90, 0.25);
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .comment-form {
        padding: 20px;
    }
    
    .form-header {
        margin-bottom: 16px;
    }
    
    .form-title {
        font-size: 15px;
    }
    
    .comment-textarea {
        min-height: 100px;
        padding: 14px 16px;
        font-size: 14px;
    }
    
    .submit-btn {
        padding: 10px 24px;
        font-size: 13px;
    }
}

@media (max-width: 480px) {
    .comment-form {
        padding: 16px;
    }
    
    .comment-form-inner {
        gap: 16px;
    }
    
    .comment-textarea {
        min-height: 90px;
        padding: 12px 14px;
        font-size: 13px;
    }
    
    .submit-btn {
        padding: 9px 20px;
        font-size: 12px;
    }
}
</style>