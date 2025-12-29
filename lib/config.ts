/**
 * Configuration de l'application
 * Centralise toutes les URLs et constantes
 */

// URL de l'API Backend
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

// Version de l'API
export const API_VERSION = "v1"

// URL complète de l'API avec version
export const API_URL = `${API_BASE_URL}/api/${API_VERSION}`

// Endpoints de l'API
export const API_ENDPOINTS = {
  // Auth
  AUTH: {
    LOGIN: `${API_URL}/auth/login`,
    REGISTER: `${API_URL}/auth/register`,
    ME: `${API_URL}/users/me`,
    LOGOUT: `${API_URL}/auth/logout`,
  },
  
  // Users
  USERS: {
    PROFILE: `${API_URL}/users/profile`,
    PHOTO: `${API_URL}/users/photo`,
    ME: `${API_URL}/users/me`,
  },
  
  // CVs
  CVS: {
    UPLOAD: `${API_URL}/cvs/upload`,
    LIST: `${API_URL}/cvs`,
    GET: (id: number) => `${API_URL}/cvs/${id}`,
    UPDATE: (id: number) => `${API_URL}/cvs/${id}/update-data`,
    DELETE: (id: number) => `${API_URL}/cvs/${id}`,
  },
  
  // Jobs
  JOBS: {
    BASE: `${API_URL}/jobs`,
    LIST: `${API_URL}/jobs`,
    SEARCH: `${API_URL}/jobs/search`,
    RECOMMENDED: `${API_URL}/jobs/recommended`,
    GET: (id: number) => `${API_URL}/jobs/${id}`,
  },
  
  // Alerts
  ALERTS: {
    LIST: `${API_URL}/alerts`,
    CREATE: `${API_URL}/alerts`,
    DELETE: (id: number) => `${API_URL}/alerts/${id}`,
  },
  
  // Interview Prep
  INTERVIEW_PREP: {
    GENERATE: `${API_URL}/interview-prep/generate`,
  },
  
  // Interview Simulation
  INTERVIEW_SIMULATION: {
    START: `${API_URL}/interview-simulation/start`,
    TRANSCRIBE: `${API_URL}/interview-simulation/transcribe`,
    SUBMIT_ANSWER: `${API_URL}/interview-simulation/submit-answer`,
    EVALUATE: (sessionId: string) => `${API_URL}/interview-simulation/evaluate/${sessionId}`,
    STATUS: (sessionId: string) => `${API_URL}/interview-simulation/session/${sessionId}/status`,
    HEALTH: `${API_URL}/interview-simulation/health`,
  },
  
  // Matching
  MATCHING: {
    MATCH_CV_TO_OFFER: `${API_URL}/matching/match-cv-to-offer`,
  },
  
  // History
  HISTORY: {
    INTERVIEWS: `${API_URL}/history/interviews`,
    GET_INTERVIEW: (id: number) => `${API_URL}/history/interviews/${id}`,
    INTERVIEW_DETAIL: (id: number) => `${API_URL}/history/interviews/${id}`,
    DELETE_INTERVIEW: (id: number) => `${API_URL}/history/interviews/${id}`,
    MATCHINGS: `${API_URL}/history/matchings`,
    MATCHING_DETAIL: (id: number) => `${API_URL}/history/matchings/${id}`,
    DELETE_MATCHING: (id: number) => `${API_URL}/history/matchings/${id}`,
    STATISTICS: `${API_URL}/history/statistics`,
  },
  
  // Favorites
  FAVORITES: {
    LIST: `${API_URL}/favorites`,
    TOGGLE: (jobOfferId: number) => `${API_URL}/favorites/toggle/${jobOfferId}`,
    CHECK: (jobOfferId: number) => `${API_URL}/favorites/check/${jobOfferId}`,
    DELETE: (jobOfferId: number) => `${API_URL}/favorites/${jobOfferId}`,
    COUNT: `${API_URL}/favorites/count`,
  },
  
  // Cover Letter
  COVER_LETTER: {
    GENERATE: `${API_URL}/cover-letter/generate`,
    HEALTH: `${API_URL}/cover-letter/health`,
  },
  
  // Admin
  ADMIN: {
    STATS: `${API_URL}/admin/stats`,
    USERS: `${API_URL}/admin/users`,
    CREATE_USER: `${API_URL}/admin/users`,
    USER_DETAIL: (userId: number) => `${API_URL}/admin/users/${userId}`,
    UPDATE_USER: (userId: number) => `${API_URL}/admin/users/${userId}`,
    DELETE_USER: (userId: number) => `${API_URL}/admin/users/${userId}`,
    USER_ACTIVITY: (userId: number) => `${API_URL}/admin/users/${userId}/activity`,
    RECENT_ACTIVITY: `${API_URL}/admin/activity/recent`,
    COUNT_BY_ROLE: `${API_URL}/admin/users/count/by-role`,
    COUNT_BY_STATUS: `${API_URL}/admin/users/count/by-status`,
  },
}

// Configuration des uploads
export const UPLOAD_CONFIG = {
  MAX_FILE_SIZE: 5 * 1024 * 1024, // 5MB
  ALLOWED_FILE_TYPES: ['application/pdf', 'image/png', 'image/jpeg'],
  ALLOWED_EXTENSIONS: ['.pdf', '.png', '.jpg', '.jpeg'],
}

// Configuration de l'authentification
export const AUTH_CONFIG = {
  TOKEN_KEY: 'token',
  USER_KEY: 'user',
  TOKEN_EXPIRY: 24 * 60 * 60 * 1000, // 24 heures en ms
}

export default {
  API_BASE_URL,
  API_VERSION,
  API_URL,
  API_ENDPOINTS,
  UPLOAD_CONFIG,
  AUTH_CONFIG,
}

