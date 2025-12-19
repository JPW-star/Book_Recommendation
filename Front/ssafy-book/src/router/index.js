import BookDetailView from "@/views/BookDetailView.vue";
import BookListView from "@/views/BookListView.vue";
import LandingView from "@/views/LandingView.vue";
import ThreadDetailView from "@/views/ThreadDetailView.vue";
import ThreadListView from "@/views/ThreadListView.vue";
import ThreadWriteView from "@/views/ThreadWriteView.vue";
import { createRouter, createWebHistory } from "vue-router";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: "/",
      name: "landing",
      component: LandingView,
    },
    {
      path: "/bookList",
      name: "bookList",
      component: BookListView,

      // https://v3.router.vuejs.org/kr/guide/advanced/navigation-guards.html
      // next : 이동을 계속 허용한다.
      beforeEnter: (to, from, next) => {
        if (!to.query.category) {
          next({
            name: "bookList",
            query: { category: 0 },
          });
        } else {
          next();
        }
      },
    },
    {
      path: "/books/:bookId",
      name: "bookDetail",
      component: BookDetailView,
    },
    {
      path: "/threads/:bookId/write",
      name: "threadWrite",
      component: ThreadWriteView,
    },

    {
      path: "/threads",
      name: "threads",
      component: ThreadListView,
    },

    {
      path: "/threads/:threadId",
      name: "threadDetail",
      component: ThreadDetailView,
    },
  ],
});

export default router;
