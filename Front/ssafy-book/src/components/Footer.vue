<template>
    <div>
        <h2>북 더 가든</h2>
        <div>
            <RouterLink :to="{ name: 'bestseller' }">Bestseller</RouterLink>
            <RouterLink :to="{ name: 'category', params: { id: 0 } }">Category</RouterLink>
            <RouterLink :to="{ name: 'thread' }">Thread</RouterLink>
            <RouterLink :to="{ name: '' }">AI 추천</RouterLink>
        </div>

        <div>
            <p>&copy; 2025 준수정원. All rights reserved.</p>
            <RouterLink :to="{ name: '' }">오류 신고</RouterLink>
        </div>
    </div>
</template>

<script setup>

</script>

<style scoped></style>