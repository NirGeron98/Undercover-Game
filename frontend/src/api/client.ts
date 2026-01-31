import axios, { AxiosError, AxiosInstance } from 'axios';
import type {
    AuthResponse,
    GoogleAuthInput,
    GameStartInput,
    GameStartResponse,
    PlayerCard,
    StartPlayerResponse,
    ApiError,
} from '../types';

// Get API base URL from environment or use relative path for proxy
const API_BASE_URL = import.meta.env.VITE_API_URL || '';

// Create axios instance
const api: AxiosInstance = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Token management
const TOKEN_KEY = 'undercover_token';

export const getToken = (): string | null => {
    return localStorage.getItem(TOKEN_KEY);
};

export const setToken = (token: string): void => {
    localStorage.setItem(TOKEN_KEY, token);
};

export const removeToken = (): void => {
    localStorage.removeItem(TOKEN_KEY);
};

// Add auth header interceptor
api.interceptors.request.use((config) => {
    const token = getToken();
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Error handler
const handleError = (error: AxiosError<ApiError>): never => {
    if (error.response?.data?.error) {
        throw new Error(error.response.data.error);
    }
    if (error.message) {
        throw new Error(error.message);
    }
    throw new Error('An unexpected error occurred');
};

// Auth API
export const authApi = {
    /**
     * Authenticate with Google OAuth
     * @param data - Contains the Google ID token
     * @returns Auth response with JWT and user info
     */
    googleAuth: async (data: GoogleAuthInput): Promise<AuthResponse> => {
        try {
            const response = await api.post<AuthResponse>('/api/auth/google', data);
            return response.data;
        } catch (error) {
            throw handleError(error as AxiosError<ApiError>);
        }
    },
};

// Game API
export const gameApi = {
    startGame: async (data: GameStartInput): Promise<GameStartResponse> => {
        try {
            const response = await api.post<GameStartResponse>('/api/game/start', data);
            return response.data;
        } catch (error) {
            throw handleError(error as AxiosError<ApiError>);
        }
    },

    getPlayerCard: async (gameId: string, playerNumber: number): Promise<PlayerCard> => {
        try {
            const response = await api.get<PlayerCard>(`/api/game/${gameId}/card/${playerNumber}`);
            return response.data;
        } catch (error) {
            throw handleError(error as AxiosError<ApiError>);
        }
    },

    getStartPlayer: async (gameId: string): Promise<StartPlayerResponse> => {
        try {
            const response = await api.get<StartPlayerResponse>(`/api/game/${gameId}/start-player`);
            return response.data;
        } catch (error) {
            throw handleError(error as AxiosError<ApiError>);
        }
    },

    finishGame: async (gameId: string): Promise<void> => {
        try {
            await api.post(`/api/game/${gameId}/finish`);
        } catch (error) {
            throw handleError(error as AxiosError<ApiError>);
        }
    },
};

export default api;
