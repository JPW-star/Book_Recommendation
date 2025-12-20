<template>
    <div>
        <h2>카테고리</h2>
        <RouterLink :to="{ name: category, params: { id: 1 } }">소설</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 2 } }">시/에세이</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 3 } }">경제/경영</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 4 } }">자기계발</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 5 } }">인문/사회/역사</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 6 } }">과학/IT</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 7 } }">어린이/청소년</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 8 } }">만화/웹툰</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 9 } }">수험서/자격증</RouterLink>
        <RouterLink :to="{ name: category, params: { id: 10 } }">기타</RouterLink>
    </div>
</template>

<script setup>

</script>

<style scoped></style>