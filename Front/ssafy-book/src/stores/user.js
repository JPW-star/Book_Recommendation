import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";
import { useAccountStore } from "@/stores/accounts";
import { useRouter } from "vue-router";

export const useUserStore = defineStore(
  "user",
  () => {
    const BASE_URL = "http://127.0.0.1:8000/api/v1/books";
    const accountStore = useAccountStore();
    const userStore = useUserStore();
    const router = useRouter();
    const user = ref(null);

    const getUser = function () {
      const headers = {};
      if (accountStore.token) {
        headers.Authorization = `Token ${accountStore.token}`;
      }

      axios({
        method: "get",
        url: `http://127.0.0.1:8000/dj-rest-auth/user/`,
        headers,
      })
        .then((res) => {
          user.value = res.data;
        })
        .catch((err) => {
          console.log(err.response.data);
        });
    };

    const likeBooks = function (book) {
      if (!accountStore.isLogin) {
        window.alert("로그인이 필요합니다.");
        router.push({ name: "signin" });
        return;
      }

      axios({
        method: "post",
        url: `${BASE_URL}/${book.id}/likes/`,
        headers: {
          Authorization: `Token ${accountStore.token}`,
        },
      })
        .then((res) => {
          console.log(book);
          book.is_liked = !book.is_liked;
          book.is_liked = res.data.liked;
        })
        .catch((err) => console.log(err.response.data));
    };

    const likeThread = function (thread) {
      if (!accountStore.isLogin) {
        window.alert("로그인이 필요합니다.");
        router.push({ name: "signin" });
        return;
      }

      axios({
        method: "post",
        url: `${BASE_URL}/${thread.id}/likes/`,
        headers: {
          Authorization: `Token ${accountStore.token}`,
        },
      })
        .then((res) => {
          thread.is_liked = !thread.is_liked;
          thread.is_liked = res.data.liked;
        })
        .catch((err) => console.log(err.response.data));
    };

    // 새 뱃지 알림 확인 및 표시
    const showBadge = function () {
      // 현재 사용자 정보 다시 조회 (notifications 포함)
      const username = user.value?.username;
      if (!username) {
        console.log("username이 없습니다.");
        return;
      }

      axios({
        method: "get",
        url: `http://127.0.0.1:8000/api/v1/accounts/profile/${username}/`,
        headers: {
          Authorization: `Token ${accountStore.token}`,
        },
      })
        .then((res) => {
          user.value = res.data;

          // 읽지 않은 뱃지 알림 찾기 (is_read가 false이고 타입이 BADGE_ACQUIRED인 것)
          const unreadBadgeNotifications = (
            user.value.notifications || []
          ).filter(
            (notification) =>
              notification.type === "BADGE_ACQUIRED" && !notification.is_read
          );

          // 새 뱃지가 있으면 alert 띄우기
          unreadBadgeNotifications.forEach((notification) => {
            alert(
              `🎉 축하합니다! 새로운 뱃지를 획득했습니다: ${notification.payload}`
            );

            // 알림 읽음 처리
            axios({
              method: "post",
              url: `http://127.0.0.1:8000/api/v1/accounts/notifications/${notification.id}/read/`,
              headers: {
                Authorization: `Token ${accountStore.token}`,
              },
            }).catch((err) => {
              console.log("알림 읽음 처리 오류:", err.response?.data || err);
            });
          });
        })
        .catch((err) => {
          console.log("뱃지 확인 오류:", err.response?.data || err);
        });
    };

    return { BASE_URL, likeBooks, likeThread, getUser, user, showBadge };
  },
  { persist: true }
);
