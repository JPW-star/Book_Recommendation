<script setup>
/**
 * FollowButton — 팔로우 토글 버튼(aria-pressed). 상태 변경은 부모가 useFollowToggle 로 한다.
 *
 * Props: username(필수, 접근 가능한 이름에 사용), following, pending, size('sm'|'md')
 * Emits: toggle
 */
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'

defineProps({
  username: { type: String, required: true },
  following: { type: Boolean, default: false },
  pending: { type: Boolean, default: false },
  size: { type: String, default: 'md', validator: (v) => ['sm', 'md'].includes(v) },
})

const emit = defineEmits(['toggle'])
</script>

<template>
  <BaseButton
    class="follow-button"
    :class="{ 'is-following': following }"
    :variant="following ? 'secondary' : 'primary'"
    :size="size"
    :aria-pressed="String(following)"
    :aria-label="`${username} 팔로우`"
    :aria-busy="pending ? 'true' : undefined"
    @click="emit('toggle')"
  >
    <template #icon>
      <AppIcon :name="following ? 'check' : 'plus'" :size="size === 'sm' ? 14 : 16" />
    </template>
    {{ following ? '팔로잉' : '팔로우' }}
  </BaseButton>
</template>

<style scoped>
.follow-button {
  min-width: 96px;
}

.follow-button.btn--sm {
  min-width: 84px;
}
</style>
