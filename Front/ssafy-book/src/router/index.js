import SigninView from "@/views/Auth/SigninView.vue";
import SignupView from "@/views/Auth/SignupView.vue";
import BestsellersView from "@/views/BestsellersView.vue";
import BookDetailView from "@/views/BookDetailView.vue";
import CategoryView from "@/views/CategoryView.vue";
import MainView from "@/views/MainView.vue";
import ProfileView from "@/views/ProfileView.vue";
import ThreadDetailView from "@/views/Thread/ThreadDetailView.vue";
import ThreadMainView from "@/views/Thread/ThreadMainView.vue";
import { createRouter, createWebHistory } from "vue-router";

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
      path: "/category/:id",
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
      path: "/thread",
      name: "thread",
      component: ThreadMainView,
    },
    {
      path: "/thread/:id",
      name: "threadDetail",
      component: ThreadDetailView,
    },
    {
      path: "/profile",
      name: "profile",
      component: ProfileView,
    },
  ],
});

export default router;
