import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE,
    headers: {
        'Content-Type': 'application/json',
    },
});

// --- Dashboard ---
export const getDashboardStats = () => api.get('/api/settings/dashboard');

// --- Gmail Auth ---
export const getGmailStatus = () => api.get('/api/gmail/auth/status');
export const initGmailAuth = () => api.get('/api/gmail/auth/init');
export const disconnectGmail = () => api.post('/api/gmail/auth/disconnect');
export const uploadCredentials = (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/gmail/auth/upload-credentials', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });
};

// --- Emails ---
export const getEmails = (skip = 0, limit = 50) =>
    api.get(`/api/emails?skip=${skip}&limit=${limit}`);
export const getEmail = (id) => api.get(`/api/emails/${id}`);
export const scanInbox = () => api.post('/api/emails/scan');

// --- Intents ---
export const getIntents = () => api.get('/api/intents');
export const createIntent = (data) => api.post('/api/intents', data);
export const updateIntent = (id, data) => api.put(`/api/intents/${id}`, data);
export const deleteIntent = (id) => api.delete(`/api/intents/${id}`);

// --- Documents ---
export const getDocuments = () => api.get('/api/documents');
export const createDocument = (data) => api.post('/api/documents', data);
export const uploadDocument = (file, title) => {
    const formData = new FormData();
    formData.append('file', file);
    if (title) formData.append('title', title);
    return api.post('/api/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });
};
export const updateDocument = (id, data) => api.put(`/api/documents/${id}`, data);
export const deleteDocument = (id) => api.delete(`/api/documents/${id}`);

// --- Settings ---
export const getSettings = () => api.get('/api/settings');
export const updateSettings = (data) => api.put('/api/settings', data);

// --- Test Classify ---
export const testClassify = (data) => api.post('/api/settings/test-classify', data);

export default api;
