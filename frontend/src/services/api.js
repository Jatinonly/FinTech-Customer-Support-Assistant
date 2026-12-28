import { apiClient } from './client';
export const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
export const api = {
 health: () => apiClient('/api/health'),
 documents: () => apiClient('/api/documents'),
 chat: (body) => apiClient('/api/chat',{method:'POST',body:JSON.stringify(body)}),
 clear: (id) => apiClient('/api/chat/'+encodeURIComponent(id),{method:'DELETE'}),
};

