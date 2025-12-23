import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";
import { useAccountStore } from "@/stores/accounts";

export const useAIstore = defineStore("ai", () => {
  const accountStore = useAccountStore();
  const aiResponse = ref(null)
  const isLoading = ref(false)

  const submitAIRequest = function(payload){
    const { genre, mood, difficulty, extra_request } = payload;

    isLoading.value = true
    aiResponse.value = null

    axios({
      method: 'post',
      url: 'http://localhost:8000/api/v1/recommendations/',
      data: {
        genre: genre,
        mood: mood,
        difficulty: difficulty, 
        extra_request: extra_request ? extra_request : ""
      },
      headers: {
        Authorization: `Token ${accountStore.token}`,
      }
    }).then((res) => {
      console.log(res.data)
      aiResponse.value = res.data
    }).catch((err) => {
      console.log(err.response.data)
    }).finally(() => {
      isLoading.value = false
    });
  }
  
  const resetResults = function() {
    aiResponse.value = null
    isLoading.value = false
  }
  
  return {submitAIRequest, aiResponse, isLoading, resetResults}
});
