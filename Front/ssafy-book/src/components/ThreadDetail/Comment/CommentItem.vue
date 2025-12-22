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
const threadStore = useThreadStore()

const props = defineProps({
    comment: Object,
})

const deleteComment = function(commentId){
    threadStore.deleteComment(commentId)
}

const createdAt = computed(() => {
    return props.comment.created_at.slice(0, 10)
})
</script>

<style scoped></style>