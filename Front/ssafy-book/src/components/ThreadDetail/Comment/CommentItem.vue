<template>
    <div v-if="comment">
        <p>{{ comment.content }}</p>
        <img src="" alt="">
        <span>{{ comment.user.username }}</span> |
        <span>{{ createdAt }}</span>
        <form @submit.prevent="deleteComment(comment.id)">
            <input type="submit" value="delete">
        </form>
        <!-- <button>good</button> -->
        <!-- <button>bad</button> -->
        <hr>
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

<style scoped></style>