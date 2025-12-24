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
          alert('회원가입이 완료되었습니다!');
          const password = password1;
          signIn({ username, password });
        })
        .catch((err) => {
          console.log(err.response.data);
          
          if (err.response && err.response.data) {
            const errorData = err.response.data;
            
            // 이미 존재하는 사용자명
            if (errorData.username) {
              const confirmed = confirm('이미 등록된 사용자 아이디입니다.\n로그인 페이지로 이동하겠습니다.');
              if (confirmed) {
                router.push({ name: 'signin' });
              }
            }
            // 비밀번호 관련 에러
            else if (errorData.password1) {
              alert('비밀번호 오류:\n' + errorData.password1.join('\n'));
            }
            else if (errorData.password2) {
              alert('비밀번호 확인 오류:\n' + errorData.password2.join('\n'));
            }
            // 이메일 에러
            else if (errorData.email) {
              alert('이메일 오류:\n' + errorData.email.join('\n'));
            }
            // 비밀번호 불일치
            else if (errorData.non_field_errors) {
              alert('회원가입 오류:\n' + errorData.non_field_errors.join('\n'));
            }
            // 기타 에러
            else {
              alert('회원가입에 실패했습니다. 다시 시도해주세요.');
            }
          } else {
            alert('서버와의 연결에 실패했습니다.');
          }
        });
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
          
          // 에러 메시지 처리
          if (err.response && err.response.data) {
            const errorData = err.response.data;
            
            // 로그인 실패 - 아이디 또는 비밀번호 오류
            if (errorData.non_field_errors) {
              alert('아이디 또는 비밀번호가 올바르지 않습니다.\n회원가입을 하지 않으셨다면 회원가입을 먼저 진행해주세요.');
            } 
            // 특정 필드 에러
            else if (errorData.username) {
              alert('아이디를 입력해주세요.');
            } 
            else if (errorData.password) {
              alert('비밀번호를 입력해주세요.');
            }
            // 기타 에러
            else {
              alert('로그인에 실패했습니다. 다시 시도해주세요.');
            }
          } else {
            alert('서버와의 연결에 실패했습니다.');
          }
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

    const deleteAccount = function(){
      axios({
        method: 'delete',
        url: `${BASE_URL}/api/v1/accounts/update/`,
        headers: {
          Authorization: `Token ${token.value}`,
        }
      }).then((res) => {
        alert('회원 탈퇴가 완료되었습니다.');
        token.value = null;
        userStore.user = null;
        router.push({ name: 'main' });
      }).catch((err) => {
        console.log(err);
        alert('회원 탈퇴 처리 중 오류가 발생했습니다.');
      })
    }

    const updateAccount = function(payload){
      const {email, password} = payload

      axios({
        method: 'put',
            url: 'http://127.0.0.1:8000/api/v1/accounts/update/',
            headers: {
                Authorization: `Token ${token.value}`
            },
            data: {
              email,
              password,
            }
      }).then((res) => {
        console.log('회원 정보 수정 완료')
        window.alert('회원 정보가 성공적으로 수정되었습니다.');
      }).catch((err) => {
        console.log(err.response.data)
      })
    }

    return { token, signIn, signUp, isLogin, logOut, deleteAccount, updateAccount };
  },
  { persist: true }
);
