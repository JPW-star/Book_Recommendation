<template>
    <div class="header" ref="headerRef" :class="{ scrolled: hasScrolled }">
        <div class="header-container">
            <div class="left">
                <h1 class="brand">
                    <RouterLink class="logo" :to="{ name: 'main' }">
                        <img src="../assets/main-logo.svg" alt="ColumBooks">
                    </RouterLink>
                </h1>
                <nav>
                    <RouterLink :to="{ name: 'bestseller' }">Bestseller</RouterLink>
                    <RouterLink :to="{ name: 'category' }">Category</RouterLink>
                    <RouterLink :to="{ name: 'thread' }">Thread</RouterLink>
                    <RouterLink :to="{ name: 'ai' }">AI 추천</RouterLink>
                </nav>
            </div>
            <div class="right">
                <form class="search-form" @submit.prevent="search">
                    <input type="text" placeholder="Search" class="search-box" v-model.trim="searchText">
                    <button type="submit" class="search-button" aria-label="Search">
                        <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                            <path d="M15.5 14h-.79l-.28-.27a6.5 6.5 0 1 0-.71.71l.27.28v.78l5 4.99L20.49 19zM10.5 14a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z" />
                        </svg>
                    </button>
                </form>

                <RouterLink :to="{ name: 'signin' }" v-if="!accountStore.isLogin" class="signin">Sign In</RouterLink>
                <RouterLink :to="{ name: 'signup' }" v-if="!accountStore.isLogin" class="signup">Sign Up</RouterLink>
                <RouterLink v-if="accountStore.isLogin && userStore.user"
                    :to="{ name: 'profile', params: { name: userStore.user.username } }"
                    class="profile">
                    <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                        <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-3.33 0-6 2.67-6 6h2c0-2.21 1.79-4 4-4s4 1.79 4 4h2c0-3.33-2.67-6-6-6z"/>
                    </svg>
                    <span>{{ userStore.user.username }}님</span>
                </RouterLink>

                <button v-if="accountStore.isLogin" class="logout" @click="logOut">Logout</button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { useAccountStore } from '@/stores/accounts';
import { useUserStore } from '@/stores/user';
import { ref, watch, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';


const accountStore = useAccountStore()
const userStore = useUserStore()
const searchText = ref('')
const router = useRouter()
const headerRef = ref(null)
const hasScrolled = ref(false)

const handleScroll = () => {
    hasScrolled.value = window.scrollY > 0
}

onMounted(() => {
    window.addEventListener('scroll', handleScroll)
})

onUnmounted(() => {
    window.removeEventListener('scroll', handleScroll)
})

const logOut = function () {
    accountStore.logOut()
}

const search = function () {
    if (searchText.value.trim() === '') {
        window.alert('검색어를 입력해주세요.')
        return
    }
    router.push({ name: 'search', query: { target: searchText.value } })
    searchText.value = ''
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
    position: sticky;
    top: 0;
    left: 0;
    z-index: 99;
    width: 100%;
    background-color: rgba(255, 255, 255, 0.3);
    border-bottom: 1px solid rgba(229, 229, 229, 0);
    box-shadow: none;
    transition: background-color 200ms ease, border-bottom-color 200ms ease, box-shadow 200ms ease;
}

.header.scrolled {
    background-color: rgba(255, 255, 255, 1);
    border-bottom: 1px solid #e5e5e5;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.header-container {
    max-width: 1440px;
    margin: 0 auto;
    height: 80px;
    padding: 0 40px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.left {
    display: flex;
    align-items: center;

}

.brand {
    margin: 0;
}

.logo {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    color: #2F5D9F;
    text-decoration: none;
}

.logo img {
    height: 30px;
    width: auto;
}

.logo-text {
    font-weight: 800;
    font-size: 22px;
    letter-spacing: 0.2px;
}

.logo-mark {
    width: 22px;
    height: 22px;
    border-radius: 6px 6px 6px 0;
    background: linear-gradient(135deg, #2F5D9F, #4A7BC8);
    transform: rotate(-10deg);
}

.logo:hover .logo-text {
    opacity: 0.9;
}

.header nav {
    display: flex;
    gap: 35px;
    margin-left: 40px;
    flex: 1;
    font-size: 14px;
    font-weight: 500;
}

.header nav a {
    position: relative;
    display: inline-block;
    color: #222;
    text-decoration: none;
}

.header nav a::after {
    content: "";
    position: absolute;
    left: 0;
    bottom: -4px;
    height: 2px;
    width: 0;
    background-color: #2F5D9F;
    transition: width 160ms ease;
}

.header nav a:hover::after,
.header nav a.router-link-active::after {
    width: 100%;
}

/* 오른쪽 영역 */
.right {
    display: flex;
    align-items: center;
    gap: 12px;
}

/* 검색창 */
.search-form {
    position: relative;
    display: flex;
    align-items: center;
}

.search-box {
    width: 250px;
    height: 36px;
    padding: 0 14px;
    padding-right: 44px;
    border-radius: 8px;
    border: none;
    background-color: #f4f4f4;
    font-size: 14px;
    outline: none;
}

.search-box:focus {
    box-shadow: 0 0 0 2px rgba(47, 93, 159, 0.15);
}


.search-button {
    position: absolute;
    right: 8px;
    top: 50%;
    transform: translateY(-50%);
    width: 28px;
    height: 28px;
    border: none;
    background: none;
    padding: 0;
    cursor: pointer;
    display: grid;
    place-items: center;
    color: #2F5D9F;
}

.search-button svg {
    width: 18px;
    height: 18px;
    fill: currentColor;
}

/* 버튼 공통 */
.signin,
.signup,
.logout,
.profile {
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
    transition: transform 120ms ease, box-shadow 120ms ease, background-color 120ms ease, color 120ms ease;
}

/* 흰 버튼 */
.signin {
    background-color: transparent;
    border: 1px solid #2F5D9F;
    color: #2F5D9F;
}

/* 파란 버튼 */
.signup {
    background-color: #2F5D9F;
    border: 1px solid #2F5D9F;
    color: #fff;
}

.logout {
    background-color: #2F5D9F;
    border: 1px solid #2F5D9F;
    color: #fff;
}

.signup:hover,
.logout:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 14px rgba(47, 93, 159, 0.18);
}

/* 프로필 버튼 */
.profile {
    background-color: transparent;
    border: 1px solid #2F5D9F;
    color: #2F5D9F;
    gap: 8px;
}

.profile svg {
    width: 18px;
    height: 18px;
    fill: currentColor;
}

.signin:hover,
.profile:hover {
    background-color: #e8f1fa;
}
</style>