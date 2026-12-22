import axios from 'axios';

const instance = axios.create({
  baseURL: `${import.meta.env.VITE_API_URL}`,
  json: true,
});

export default {
  async call(method, resource, data = null, token = null) {
    const headers = {
      'Content-Type': 'application/json',
    };
    if (token != null) {
      headers.authorization = 'Bearer ' + token;
    }

    const response = await instance({
      method,
      headers: headers,
      url: resource,
      data,
    });

    return { status: response.status, data: response.data };
  },
  getQuizInfo() {
    return this.call('get', 'quiz-info');
  },
  getQuestion(position) {
    return this.call('get', `questions?position=${position}`);
  },
  login(password) {
    return this.call('post', 'login', { password });
  },
  getAllQuestions(token) {
    return this.call('get', 'questions/all', null, token);
  },
  getQuestionById(id, token) {
    return this.call('get', `questions/${id}`, null, token);
  },
  createQuestion(question, token) {
    return this.call('post', 'questions', question, token);
  },
  updateQuestion(id, question, token) {
    return this.call('put', `questions/${id}`, question, token);
  },
  deleteQuestion(id, token) {
    return this.call('delete', `questions/${id}`, null, token);
  },
  saveParticipation(playerName, answers) {
    return this.call('post', 'participations', {
      playerName: playerName,
      answers: answers,
    });
  },
};
