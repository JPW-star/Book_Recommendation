import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";
import { useAccountStore } from "@/stores/accounts";

export const useUserStore = defineStore("user", () => {
  const BASE_URL = "http://127.0.0.1:8000/api/v1/books";
  const accountStore = useAccountStore()
  const followings = ref([]);
  const users = ref([]);

  const getFollowings = function () {
    axios({});
  };

  const getUsers = function(){
    axios({
        
    })
  }

  const likeBooks = function(payload){
    const {bookId} = payload
    axios({
      method: 'post',
      url: `${BASE_URL}/${bookId}/likes/`,
      headers: {
        Authorization: `Token ${accountStore.token}`,
      },
    }).then((res) => {
      console.log(res.data)
      console.log('책 좋아요~')
    }).catch(err => console.log(err.response.data))
  }

  return { BASE_URL, likeBooks };
});
