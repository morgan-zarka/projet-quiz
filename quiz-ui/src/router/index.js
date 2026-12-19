import { createRouter, createWebHistory } from 'vue-router';
import HomePage from '../views/HomePage.vue';
import NewQuizPage from '../views/NewQuizPage.vue';
import QuestionsManager from '../views/QuestionsManager.vue';
import ScorePage from '../views/ScorePage.vue'; // Assuming you have a ScorePage.vue component

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'HomePage',
      component: HomePage,
    },
    {
      path: '/new-quiz',
      name: 'NewQuizPage',
      component: NewQuizPage,
    },
    {
      path: '/questions',
      name: 'Quiz',
      component: QuestionsManager,
    },
    {
      path: '/score',
      name: 'Score',
      component: ScorePage, // Assuming you have a ScorePage.vue component
    },
  ],
});

export default router;
