<template>
    <div>
        <h2>카테고리</h2>
        <RouterLink :to="{ name: category, params: { id: 0 } }">소설/시/희곡</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 0 } }">경제/경영</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 0 } }">자기계발</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 0 } }">인문/교양</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 0 } }">취미/실용</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 0 } }">어린이/청소년</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 0 } }">과학</RouterLink>
    </div>
</template>

<script setup>

</script>

<style scoped></style>