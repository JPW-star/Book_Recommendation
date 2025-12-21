<template>
    <footer>
        <!-- <h2 class="logo">Book the Garden</h2> -->
        <!-- <div>
            <RouterLink :to="{ name: 'bestseller' }">Bestseller</RouterLink>
            <RouterLink :to="{ name: 'category' }">Category</RouterLink>
            <RouterLink :to="{ name: 'thread' }">Thread</RouterLink>
            <RouterLink :to="{ name: 'ai' }">AI 추천</RouterLink>
        </div> -->

        <p class="copy">&copy; 2025 준수정원. All rights reserved.</p>
        <!-- name 수정 필요 -->
        <!-- <RouterLink :to="{ name: 'main' }">오류 신고</RouterLink> -->

    </footer>
</template>

<script setup>

</script>

<style scoped>
footer {
    width: 100%;
    height: 50px;
    padding: 0 40px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 15px;
    background-color: rgba(255, 255, 255, 1);
    border-top: 1px solid #e5e5e5;
}

.copy {
    font-size: 14px;
    color: #bbb;
}
</style>