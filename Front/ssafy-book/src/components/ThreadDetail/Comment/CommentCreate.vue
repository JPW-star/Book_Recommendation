<template>
    <div class="comment-form">
        <form @submit.prevent="createComment">
            <textarea id="" v-model.trim="content" placeholder="Enter Comment..."></textarea>
            <input type="submit" value="submit">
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

<style scoped></style>