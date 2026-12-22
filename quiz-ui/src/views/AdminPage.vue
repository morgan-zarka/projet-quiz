<script setup>
import { onMounted, ref } from 'vue';
import ImageUpload from '../components/ImageUpload.vue';
import quizApiService from '../services/QuizApiService';

const token = ref(localStorage.getItem('adminToken') || '');
const password = ref('');
const questions = ref([]);
const question = ref(newQuestion());
const editingId = ref(null);
const errorMessage = ref('');
const successMessage = ref('');
const isLoading = ref(false);

function newQuestion(position = 1) {
  return {
    position,
    title: '',
    text: '',
    image: '',
    possibleAnswers: [
      { text: '', isCorrect: true },
      { text: '', isCorrect: false },
      { text: '', isCorrect: false },
      { text: '', isCorrect: false },
    ],
  };
}

function showError(error) {
  errorMessage.value = error.response?.data?.error || 'Une erreur est survenue.';
}

async function loadQuestions() {
  const response = await quizApiService.getAllQuestions(token.value);
  questions.value = response.data;
}

async function login() {
  errorMessage.value = '';
  successMessage.value = '';
  isLoading.value = true;

  try {
    const response = await quizApiService.login(password.value);
    token.value = response.data.token;
    localStorage.setItem('adminToken', token.value);
    password.value = '';
    await loadQuestions();
  } catch (error) {
    showError(error);
  } finally {
    isLoading.value = false;
  }
}

async function editQuestion(id) {
  errorMessage.value = '';
  successMessage.value = '';
  isLoading.value = true;

  try {
    const response = await quizApiService.getQuestionById(id, token.value);
    question.value = {
      ...response.data,
      image: response.data.image || '',
      possibleAnswers: response.data.possibleAnswers.map((answer) => ({ ...answer })),
    };
    editingId.value = id;
  } catch (error) {
    showError(error);
  } finally {
    isLoading.value = false;
  }
}

function startNewQuestion() {
  editingId.value = null;
  question.value = newQuestion(questions.value.length + 1);
  errorMessage.value = '';
  successMessage.value = '';
}

function addAnswer() {
  question.value.possibleAnswers.push({ text: '', isCorrect: false });
}

function removeAnswer(index) {
  if (question.value.possibleAnswers.length <= 2) {
    errorMessage.value = 'Une question doit avoir au moins deux réponses.';
    return;
  }

  const removedAnswer = question.value.possibleAnswers.splice(index, 1)[0];
  if (removedAnswer.isCorrect) {
    question.value.possibleAnswers[0].isCorrect = true;
  }
}

function markAnswerAsCorrect(index) {
  question.value.possibleAnswers.forEach((answer, answerIndex) => {
    answer.isCorrect = answerIndex === index;
  });
}

function imageFileChangedHandler(image) {
  question.value.image = image;
  errorMessage.value = '';
}

async function saveQuestion() {
  errorMessage.value = '';
  successMessage.value = '';

  const isEditing = editingId.value !== null;
  const correctAnswers = question.value.possibleAnswers.filter((answer) => answer.isCorrect);
  if (correctAnswers.length !== 1) {
    errorMessage.value = 'Choisissez exactement une bonne réponse.';
    return;
  }

  const questionData = {
    ...question.value,
    image: question.value.image.trim() || null,
  };

  isLoading.value = true;
  try {
    if (!isEditing) {
      await quizApiService.createQuestion(questionData, token.value);
    } else {
      await quizApiService.updateQuestion(editingId.value, questionData, token.value);
    }

    await loadQuestions();
    startNewQuestion();
    successMessage.value = isEditing
      ? 'La question a été modifiée.'
      : 'La question a été ajoutée.';
  } catch (error) {
    showError(error);
  } finally {
    isLoading.value = false;
  }
}

async function deleteQuestion(id) {
  if (!window.confirm('Supprimer cette question ?')) {
    return;
  }

  errorMessage.value = '';
  successMessage.value = '';
  isLoading.value = true;
  try {
    await quizApiService.deleteQuestion(id, token.value);
    await loadQuestions();
    if (editingId.value === id) {
      startNewQuestion();
    }
    successMessage.value = 'La question a été supprimée.';
  } catch (error) {
    showError(error);
  } finally {
    isLoading.value = false;
  }
}

function logout() {
  token.value = '';
  localStorage.removeItem('adminToken');
  questions.value = [];
  startNewQuestion();
}

onMounted(async () => {
  if (!token.value) {
    return;
  }

  try {
    await loadQuestions();
  } catch (error) {
    if (error.response?.status === 401 || error.response?.status === 403) {
      logout();
    } else {
      showError(error);
    }
  }
});
</script>

<template>
  <main class="admin-page">
    <section v-if="!token" class="admin-card">
      <h2>Administration</h2>
      <p>Connectez-vous pour gérer les questions du quiz.</p>

      <form class="login-form" @submit.prevent="login">
        <label for="admin-password">Mot de passe</label>
        <input
          id="admin-password"
          v-model="password"
          type="password"
          required
          autocomplete="current-password"
        />
        <button type="submit" :disabled="isLoading">Se connecter</button>
      </form>
    </section>

    <section v-else class="admin-content">
      <div class="page-heading">
        <div>
          <h2>Gérer les questions</h2>
          <p>{{ questions.length }} question(s) dans le quiz</p>
        </div>
        <button class="secondary-button" type="button" @click="logout">Se déconnecter</button>
      </div>

      <p v-if="errorMessage" class="message error-message" role="alert">{{ errorMessage }}</p>
      <p v-if="successMessage" class="message success-message" role="status">{{ successMessage }}</p>

      <div class="admin-layout">
        <section class="admin-card">
          <h3>Questions</h3>
          <p v-if="questions.length === 0" class="empty-message">Aucune question pour le moment.</p>
          <ol v-else class="question-list">
            <li v-for="item in questions" :key="item.id">
              <button
                class="question-link"
                type="button"
                :disabled="isLoading"
                @click="editQuestion(item.id)"
              >
                {{ item.position }}. {{ item.title }}
              </button>
              <button
                class="delete-button"
                type="button"
                :disabled="isLoading"
                :aria-label="`Supprimer ${item.title}`"
                @click="deleteQuestion(item.id)"
              >
                Supprimer
              </button>
            </li>
          </ol>
          <button class="secondary-button" type="button" @click="startNewQuestion">
            Ajouter une question
          </button>
        </section>

        <section class="admin-card">
          <h3>{{ editingId === null ? 'Nouvelle question' : 'Modifier la question' }}</h3>
          <form class="question-form" @submit.prevent="saveQuestion">
            <label for="question-position">Position</label>
            <input
              id="question-position"
              v-model.number="question.position"
              type="number"
              min="1"
              :max="questions.length + (editingId === null ? 1 : 0)"
              required
            />

            <label for="question-title">Titre</label>
            <input id="question-title" v-model="question.title" type="text" required />

            <label for="question-text">Texte de la question</label>
            <textarea id="question-text" v-model="question.text" rows="3" required />

            <label>Image de la question (facultatif)</label>
            <ImageUpload
              :file-data-url="question.image"
              @file-change="imageFileChangedHandler"
            />

            <fieldset>
              <legend>Réponses — cochez la bonne réponse</legend>
              <div v-for="(answer, index) in question.possibleAnswers" :key="index" class="answer-row">
                <input
                  :checked="answer.isCorrect"
                  :name="`correct-answer-${editingId || 'new'}`"
                  type="radio"
                  :aria-label="`Réponse ${index + 1} correcte`"
                  @change="markAnswerAsCorrect(index)"
                />
                <input
                  v-model="answer.text"
                  type="text"
                  :aria-label="`Texte de la réponse ${index + 1}`"
                  required
                />
                <button
                  class="delete-button"
                  type="button"
                  :disabled="question.possibleAnswers.length <= 2"
                  @click="removeAnswer(index)"
                >
                  Retirer
                </button>
              </div>
            </fieldset>

            <button class="secondary-button" type="button" @click="addAnswer">
              Ajouter une réponse
            </button>
            <button type="submit" :disabled="isLoading">
              {{ editingId === null ? 'Enregistrer la question' : 'Enregistrer les modifications' }}
            </button>
          </form>
        </section>
      </div>
    </section>

    <p v-if="errorMessage && !token" class="message error-message" role="alert">
      {{ errorMessage }}
    </p>
  </main>
</template>

<style scoped>
.admin-page {
  width: 100%;
  padding: 32px 20px;
}

.admin-content {
  display: grid;
  gap: 20px;
}

.admin-layout {
  display: grid;
  grid-template-columns: 0.8fr 1.2fr;
  align-items: start;
  gap: 20px;
}

.admin-card {
  padding: 24px;
  border: 1px solid var(--red-border);
  border-radius: 16px;
  background: white;
}

.admin-card h2,
.admin-card h3,
.page-heading h2 {
  margin-bottom: 8px;
  color: var(--dark-blue);
}

.page-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.login-form,
.question-form {
  display: grid;
  gap: 10px;
  margin-top: 20px;
}

input,
textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid var(--red-border);
  border-radius: 8px;
  font: inherit;
}

input[type='radio'] {
  width: auto;
  accent-color: var(--red-dark);
}

button {
  padding: 10px 14px;
  border: 0;
  border-radius: 8px;
  background: var(--red-dark);
  color: white;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

button:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.secondary-button {
  border: 1px solid var(--red-dark);
  background: white;
  color: var(--red-dark);
}

.question-list {
  display: grid;
  gap: 8px;
  margin: 16px 0;
  padding-left: 24px;
}

.question-list li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.question-link {
  padding: 6px 0;
  background: none;
  color: var(--dark-blue);
  text-align: left;
}

.delete-button {
  padding: 6px 8px;
  background: var(--red-soft);
  color: var(--red-dark);
}

fieldset {
  display: grid;
  gap: 10px;
  margin: 8px 0;
  padding: 12px;
  border: 1px solid var(--red-border);
  border-radius: 8px;
}

legend {
  padding: 0 4px;
  font-weight: 600;
}

.answer-row {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 8px;
}

.message {
  padding: 12px;
  border-radius: 8px;
}

.error-message {
  background: #fff0f0;
  color: #9c2020;
}

.success-message {
  background: #eef8ee;
  color: #246b2a;
}

.empty-message {
  margin: 16px 0;
}
</style>
