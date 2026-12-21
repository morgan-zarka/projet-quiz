<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import QuestionDisplay from '../components/QuestionDisplay.vue';
import quizApiService from '../services/QuizApiService';
import ParticipationStorageService from '../services/ParticipationStorageService';

const currentQuestionPosition = ref(1);
const totalNumberOfQuestion = ref(null);
const currentQuestion = ref(null);
const answers = ref([]);

const router = useRouter();

onMounted(async () => {
  try {
    const quizInfoResponse = await quizApiService.getQuizInfo();
    totalNumberOfQuestion.value = quizInfoResponse.data.size;
    const response = await quizApiService.getQuestion(currentQuestionPosition.value);
    currentQuestion.value = response.data;
  } catch (error) {
    console.error('Error fetching questions:', error);
  }
});

const answerClickedHandler = async (answerIndex) => {
  answers.value.push(answerIndex + 1);

  if (currentQuestionPosition.value >= totalNumberOfQuestion.value) {
    endQuiz();
    return;
  }

  currentQuestionPosition.value++;
  const response = await quizApiService.getQuestion(currentQuestionPosition.value);
  currentQuestion.value = response.data;
};

const endQuiz = async () => {
  try {
    const response = await quizApiService.saveParticipation(
      ParticipationStorageService.getPlayerName(),
      answers.value
    );
    ParticipationStorageService.saveParticipationScore(response.data.score);
    router.push('/score');
  } catch (error) {
    console.error('Error saving participation:', error);
  }
};
</script>

<template>
  <div>
    <h1>Question {{ currentQuestionPosition }} / {{ totalNumberOfQuestion }}</h1>
    <QuestionDisplay
      v-if="currentQuestion"
      :currentQuestion="currentQuestion"
      @click-on-answer="answerClickedHandler"
    />
  </div>
</template>

<style scoped>
div {
  display: grid;
  margin-top: auto;
  margin-bottom: auto;
  padding: 0 35px;
}
</style>
