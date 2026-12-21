<script setup>
/**
 * ThreadActions — 스레드 상세의 수정·삭제·신고(+ staff 숨김 해제) 버튼. 어떤 버튼을 보일지는 permissions 로 정한다.
 *
 * Props
 * - threadId (필수)
 * - permissions: {canEdit, canDelete, canReport} (thread/permissions.js)
 * - deleting: 삭제 요청 중
 * - canUnhide: 숨김 처리된 글을 staff 가 볼 때 true → '숨김 해제' 버튼
 * - unhiding: 숨김 해제 요청 중
 * Emits: delete, report, unhide
 */
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'

defineProps({
  threadId: { type: Number, required: true },
  permissions: {
    type: Object,
    default: () => ({ canEdit: false, canDelete: false, canReport: false }),
  },
  deleting: { type: Boolean, default: false },
  canUnhide: { type: Boolean, default: false },
  unhiding: { type: Boolean, default: false },
})

const emit = defineEmits(['delete', 'report', 'unhide'])
</script>

<template>
  <BaseButton
    v-if="canUnhide"
    variant="secondary"
    size="sm"
    :loading="unhiding"
    @click="emit('unhide')"
  >
    <template #icon><AppIcon name="shield" :size="16" /></template>
    숨김 해제
  </BaseButton>
  <BaseButton
    v-if="permissions.canEdit"
    variant="secondary"
    size="sm"
    :to="{ name: 'threadEdit', params: { id: threadId } }"
  >
    <template #icon><AppIcon name="edit" :size="16" /></template>
    수정
  </BaseButton>
  <BaseButton
    v-if="permissions.canDelete"
    variant="ghost"
    size="sm"
    class="thread-actions__delete"
    :loading="deleting"
    @click="emit('delete')"
  >
    <template #icon><AppIcon name="trash" :size="16" /></template>
    삭제
  </BaseButton>
  <BaseButton v-if="permissions.canReport" variant="ghost" size="sm" @click="emit('report')">
    <template #icon><AppIcon name="flag" :size="16" /></template>
    신고
  </BaseButton>
</template>

<style scoped>
.thread-actions__delete:hover {
  color: var(--danger-strong);
}
</style>
