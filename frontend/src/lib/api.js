import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 20000,
})

export const fetchCurrent = (payload) => api.post('/advisory/current', payload)
export const fetchForecast = (payload) => api.post('/advisory/forecast', payload)
export const fetchHeatmap = (payload) => api.post('/advisory/heatmap', payload)
export const askAdvisor = (payload) => api.post('/advisory/query', payload)