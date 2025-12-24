import AiView from "@/views/AiView.vue";
import SigninView from "@/views/Auth/SigninView.vue";
import SignupView from "@/views/Auth/SignupView.vue";
import BestsellersView from "@/views/BestsellersView.vue";
import BookDetailView from "@/views/BookDetailView.vue";
import CategoryView from "@/views/CategoryView.vue";
import MainView from "@/views/MainView.vue";
import ProfileView from "@/views/ProfileView.vue";
import SearchResultView from "@/views/SearchResultView.vue";
import ThreadCreateView from "@/views/Thread/ThreadCreateView.vue";
import ThreadDetailView from "@/views/Thread/ThreadDetailView.vue";
import ThreadMainView from "@/views/Thread/ThreadMainView.vue";
import { createRouter, createWebHistory } from "vue-router";
import { useAccountStore } from "@/stores/accounts.js";
import UpdateAccountView from "@/views/Auth/UpdateAccountView.vue";
import DeleteAccountView from "@/views/Auth/DeleteAccountView.vue";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: "/",
      name: "main",
      component: MainView,
    },
    {
      path: "/bestseller",
      name: "bestseller",
      component: BestsellersView,
    },
    {
      path: "/book/:id",
      name: "bookDetail",
      component: BookDetailView,
    },
    {
      path: "/category",
      name: "category",
      component: CategoryView,
    },
    {
      path: "/signup",
      name: "signup",
      component: SignupView,
    },
    {
      path: "/signin",
      name: "signin",
      component: SigninView,
    },
    {
      path: "/update/account/:name",
      name: "updateAccount",
      component: UpdateAccountView,
    },
    {
      path: "/delete/account/:name",
      name: "deleteAccount",
      component: DeleteAccountView,
    },
    {
      path: "/thread",
      name: "thread",
      component: ThreadMainView,
    },
    {
      path: "/:bookId/thread/create",
      name: "threadCreate",
      component: ThreadCreateView,
    },
    {
      path: "/:bookId/thread/:threadId",
      name: "threadDetail",
      component: ThreadDetailView,
    },
    {
      path: "/profile/:name",
      name: "profile",
      component: ProfileView,
    },
    {
      path: "/ai",
      name: "ai",
      component: AiView,
    },
    {
      path: "/search",
      name: "search",
      component: SearchResultView,
    },
  ],
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    }

    return { top: 0 }
  },
});

router.beforeEach((to, from) => {
  const accountStore = useAccountStore();

  if (to.name === 'threadCreate' && !accountStore.isLogin){
    window.alert('로그인이 필요합니다.')
    return {name: 'signin'}
  }});


export default router;
