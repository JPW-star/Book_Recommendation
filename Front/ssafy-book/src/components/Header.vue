<template>
    <div class="header">
        <div class="left">
            <h1>
                <RouterLink :to="{ name: 'main' }">Book the Garden</RouterLink>
            </h1>
            <nav>
                <RouterLink :to="{ name: 'bestseller' }">Bestseller</RouterLink>
                <RouterLink :to="{ name: 'category' }">Category</RouterLink>
                <RouterLink :to="{ name: 'thread' }">Thread</RouterLink>
                <RouterLink :to="{ name: 'ai' }">AI 추천</RouterLink>
            </nav>
        </div>
        <div class="right">
            <form @submit.prevent="search">
                <input type="text" placeholder="Search" class="search-box" v-model="searchText">
                <input type="submit" value="search">
            </form>

            <RouterLink :to="{ name: 'signin' }" v-if="!accountStore.isLogin" class="signin">Sign In</RouterLink>
            <RouterLink :to="{ name: 'signup' }" v-if="!accountStore.isLogin" class="signup">Sign Up</RouterLink>
            <RouterLink v-if="accountStore.isLogin && userStore.user"
                :to="{ name: 'profile', params: { name: userStore.user.username } }">Profile
            </RouterLink>

            <button v-if="accountStore.isLogin" @click="logOut">Logout</button>
        </div>
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { useAccountStore } from '@/stores/accounts';
import { useUserStore } from '@/stores/user';
import { ref, watch } from 'vue';
import { useRouter } from 'vue-router';


const accountStore = useAccountStore()
const userStore = useUserStore()
const searchText = ref('')
const router = useRouter()

const logOut = function () {
    accountStore.logOut()
}

const search = function () {
    router.push({ name: 'search', query: { target: searchText.value } })
}

watch(
    () => accountStore.token,
    (newToken) => {
        if (newToken) {
            userStore.getUser()
        } else {
            userStore.user = null
        }
    },
    { immediate: true }
)

</script>

<style scoped>
.header {
    width: 100%;
    height: 80px;
    padding: 0 40px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: rgba(255, 255, 255, 1);
    border-bottom: 1px solid #e5e5e5;

    /* position: fixed; */
    top: 0;
    left: 0;
    z-index: 99;
}

.left {
    display: flex;
    align-items: center;

}

.header nav {
    display: flex;
    gap: 35px;
    margin-left: 40px;
    flex: 1;
    font-size: 14px;
    font-weight: 500;
}

/* 오른쪽 영역 */
.right {
    display: flex;
    align-items: center;
    gap: 12px;
}

/* 검색창 */
.search-box {
    width: 250px;
    height: 36px;
    padding: 0 14px;
    border-radius: 8px;
    border: none;
    background-color: #f4f4f4;
    font-size: 14px;
    outline: none;
}

.header__search::placeholder {
    color: #aaa;
}

/* 버튼 공통 */
.signin,
.signup {
    height: 36px;
    padding: 0 16px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-decoration: none;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* 흰 버튼 */
.signin {
    background-color: transparent;
    border: 1px solid #2f4f3a;
    color: #2f4f3a;
}

/* 초록 버튼 */
.signup {
    background-color: #2f4f3a;
    border: 1px solid #2f4f3a;
    color: #fff;
}
</style>