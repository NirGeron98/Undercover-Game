import {
    createContext,
    useContext,
    useState,
    useEffect,
    useCallback,
    ReactNode,
} from 'react';
import type { User } from '../types';
import { authApi, getToken, setToken, removeToken } from '../api/client';
import { useLanguage } from './LanguageContext';

interface AuthContextType {
    user: User | null;
    isAuthenticated: boolean;
    isLoading: boolean;
    loginWithGoogle: (idToken: string) => Promise<void>;
    logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const USER_KEY = 'undercover_user';

interface AuthProviderProps {
    children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
    const [user, setUser] = useState<User | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const { setLanguage } = useLanguage();

    // Check for existing session on mount
    useEffect(() => {
        const token = getToken();
        const storedUser = localStorage.getItem(USER_KEY);

        if (token && storedUser) {
            try {
                const parsedUser = JSON.parse(storedUser) as User;
                setUser(parsedUser);
                // Set language from user preference
                if (parsedUser.defaultLanguage) {
                    setLanguage(parsedUser.defaultLanguage);
                }
            } catch {
                // Invalid stored data, clear it
                removeToken();
                localStorage.removeItem(USER_KEY);
            }
        }

        setIsLoading(false);
    }, [setLanguage]);

    /**
     * Authenticate with Google OAuth
     * @param idToken - Google ID token from Google Identity Services
     */
    const loginWithGoogle = useCallback(async (idToken: string) => {
        const response = await authApi.googleAuth({ id_token: idToken });
        setToken(response.accessToken);
        localStorage.setItem(USER_KEY, JSON.stringify(response.user));
        setUser(response.user);

        // Set language from user preference
        if (response.user.defaultLanguage) {
            setLanguage(response.user.defaultLanguage);
        }
    }, [setLanguage]);

    const logout = useCallback(() => {
        removeToken();
        localStorage.removeItem(USER_KEY);
        setUser(null);

        // Also sign out from Google if available
        if (window.google?.accounts?.id) {
            window.google.accounts.id.disableAutoSelect();
        }
    }, []);

    const value: AuthContextType = {
        user,
        isAuthenticated: !!user,
        isLoading,
        loginWithGoogle,
        logout,
    };

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth(): AuthContextType {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}
