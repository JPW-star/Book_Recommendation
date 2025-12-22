import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";
import { useRouter } from "vue-router";
import { useUserStore } from "./user";

export const useAccountStore = defineStore(
  "account",
  () => {
    const token = ref(null);
    const BASE_URL = "http://127.0.0.1:8000";
    const router = useRouter();
    const userStore = useUserStore()
    // 회원가입
    const signUp = function (payload) {
      const { username, password1, password2, email } = payload;

      axios({
        method: "post",
        url: `${BASE_URL}/dj-rest-auth/registration/`,
        data: {
          username,
          password1,
          password2,
          email,
        },
      })
        .then((res) => {
          const password = password1;
          signIn({ username, password });
        })
        .catch((err) => console.log(err.response.data));
    };

    // 로그인
    const signIn = function (payload) {
      const { username, password } = payload;

      axios({
        method: "post",
        url: `${BASE_URL}/dj-rest-auth/login/`,
        data: {
          username,
          password,
        },
      })
        .then((res) => {
          token.value = res.data.key;
          router.push({ name: "main" });
        })
        .catch((err) => {
          console.log(err.response.data);
        });
    };

    const isLogin = computed(() => {
      return token.value ? true : false;
    });

    const logOut = function () {
      axios({
        method: "post",
        url: `${BASE_URL}/dj-rest-auth/logout/`,
      }).then((res) => {
        token.value = null;
        userStore.user = null
        router.push({ name: "main" });
      });
    };

    return { token, signIn, signUp, isLogin, logOut };
  },
  { persist: true }
);
