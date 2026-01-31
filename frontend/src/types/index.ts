// User types
export interface User {
    id: string;
    name: string;
    email: string;
    picture: string;
    defaultLanguage: Language;
}

// Language types
export type Language = 'he' | 'en';

// Auth types
export interface AuthResponse {
    accessToken: string;
    user: User;
}

export interface GoogleAuthInput {
    id_token: string;
}

// Game types
export interface GameStartInput {
    playersCount: number;
    impostersCount: number;
    language: Language;
}

export interface GameStartResponse {
    gameId: string;
    playersCount: number;
}

export type PlayerRole = 'citizen' | 'imposter';

export interface PlayerCard {
    playerNumber: number;
    role: PlayerRole;
    text: string;
    language: Language;
}

export interface StartPlayerResponse {
    startPlayer: number;
}

// API Error
export interface ApiError {
    error: string;
    status: number;
}
