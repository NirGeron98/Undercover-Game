import { useEffect, useRef, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

// Google Client ID from environment
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

export default function LoginPage() {
    const { loginWithGoogle } = useAuth();
    const { t, language, setLanguage } = useLanguage();

    const googleButtonRef = useRef<HTMLDivElement>(null);
    const [error, setError] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [isGoogleLoaded, setIsGoogleLoaded] = useState(false);

    // Load Google Identity Services script
    useEffect(() => {
        const script = document.createElement('script');
        script.src = 'https://accounts.google.com/gsi/client';
        script.async = true;
        script.defer = true;
        script.onload = () => setIsGoogleLoaded(true);
        script.onerror = () => setError('Failed to load Google Sign-In');
        document.head.appendChild(script);

        return () => {
            // Cleanup script on unmount
            const existingScript = document.querySelector('script[src="https://accounts.google.com/gsi/client"]');
            if (existingScript) {
                existingScript.remove();
            }
        };
    }, []);

    // Initialize Google Sign-In when script is loaded
    useEffect(() => {
        if (!isGoogleLoaded || !window.google || !googleButtonRef.current) return;

        if (!GOOGLE_CLIENT_ID) {
            setError('Google Client ID not configured');
            return;
        }

        try {
            window.google.accounts.id.initialize({
                client_id: GOOGLE_CLIENT_ID,
                callback: handleGoogleCallback,
                auto_select: false,
                cancel_on_tap_outside: true,
            });

            // Render the Google Sign-In button
            window.google.accounts.id.renderButton(googleButtonRef.current, {
                type: 'standard',
                theme: 'filled_blue',
                size: 'large',
                text: 'signin_with',
                shape: 'rectangular',
                width: 300,
                locale: language === 'he' ? 'he' : 'en',
            });
        } catch (err) {
            console.error('Failed to initialize Google Sign-In:', err);
            setError('Failed to initialize Google Sign-In');
        }
    }, [isGoogleLoaded, language]);

    const handleGoogleCallback = async (response: { credential: string }) => {
        setError('');
        setIsLoading(true);

        try {
            await loginWithGoogle(response.credential);
            // Navigation will happen automatically via protected routes
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Authentication failed');
        } finally {
            setIsLoading(false);
        }
    };

    const toggleLanguage = () => {
        const newLang = language === 'he' ? 'en' : 'he';
        setLanguage(newLang);
    };

    return (
        <div className="page-container">
            {/* Language Toggle */}
            <div className="language-toggle">
                <button
                    type="button"
                    className="language-toggle-btn"
                    onClick={toggleLanguage}
                >
                    {language === 'he' ? 'EN' : 'עב'}
                </button>
            </div>

            <div className="card slide-up">
                <div className="card-header">
                    <h1 className="card-title">{t('login.title')}</h1>
                    <p className="card-subtitle">{t('login.subtitle')}</p>
                </div>

                {error && <div className="error-message">{error}</div>}

                {isLoading && (
                    <div className="loading-container">
                        <div className="loading-spinner" />
                        <p className="text-secondary text-sm mt-md">{t('common.loading')}</p>
                    </div>
                )}

                {/* Google Sign-In Button */}
                <div className="google-signin-container">
                    <div
                        ref={googleButtonRef}
                        className="google-button-wrapper"
                        style={{ display: isLoading ? 'none' : 'flex', justifyContent: 'center' }}
                    />
                </div>

                {!isGoogleLoaded && !error && (
                    <div className="loading-container">
                        <div className="loading-spinner" />
                    </div>
                )}
            </div>
        </div>
    );
}
