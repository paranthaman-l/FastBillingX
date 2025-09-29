import axios from 'axios';

// Create an Axios instance pre-configured with the backend URL.
// The default URL for FastAPI is http://127.0.0.1:8000
const api = axios.create({
  baseURL: 'http://localhost:8000',
});

export default api;