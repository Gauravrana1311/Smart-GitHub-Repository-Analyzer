import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const analyzeGitHubProfile = async (username) => {
  try {
    const response = await api.post(`/analyze/${username}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: 'Analysis failed' };
  }
};

export const getSavedAnalysis = async (username) => {
  try {
    const response = await api.get(`/analysis/${username}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: 'Analysis not found' };
  }
};

export const listAllAnalyses = async () => {
  try {
    const response = await api.get('/analyses');
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: 'Failed to fetch analyses' };
  }
};

export default api;
