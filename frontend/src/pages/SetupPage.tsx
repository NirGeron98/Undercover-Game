import { useState, FormEvent, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { gameApi } from '../api/client';
import type { Language } from '../types';

const MIN_PLAYERS = 3;
const MAX_PLAYERS = 20;

export default function SetupPage() {
    const navigate = useNavigate();
    const { user, logout } = useAuth();
    const { t, language, setLanguage } = useLanguage();

    const [playersCount, setPlayersCount] = useState(5);
    const [impostersCount, setImpostersCount] = useState(1);
    const [gameLanguage, setGameLanguage] = useState<Language>(language);
    const [error, setError] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    // Calculate max imposters (floor of players/2)
    const maxImposters = useMemo(() => Math.floor(playersCount / 2), [playersCount]);

    // Adjust imposters count when players count changes
    const handlePlayersChange = (count: number) => {
        setPlayersCount(count);
        const newMaxImposters = Math.floor(count / 2);
        if (impostersCount > newMaxImposters) {
            setImpostersCount(newMaxImposters);
        }
    };

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError('');
        setIsLoading(true);

        try {
            const result = await gameApi.startGame({
                playersCount,
                impostersCount,
                language: gameLanguage,
            });

            // Set the UI language to match the game language
            setLanguage(gameLanguage);

            // Navigate to reveal page
            navigate(`/reveal/${result.gameId}`, {
                state: { playersCount: result.playersCount },
            });
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to start game');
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
            {/* Header */}
            <header className="header">
                <div className="header-logo">{t('common.appName')}</div>
                <div className="header-actions">
                    <button
                        type="button"
                        className="language-toggle-btn"
                        onClick={toggleLanguage}
                    >
                        {language === 'he' ? 'EN' : 'עב'}
                    </button>
                    <button type="button" className="logout-btn" onClick={logout}>
                        {t('header.logout')}
                    </button>
                </div>
            </header>

            <div className="card slide-up" style={{ marginTop: '60px' }}>
                <div className="card-header">
                    <h1 className="card-title">{t('setup.title')}</h1>
                    <p className="card-subtitle">{t('setup.subtitle')}</p>
                </div>

                {/* Game Info */}
                <div className="setup-info">
                    <div className="setup-info-item">
                        <span className="setup-info-value">{MIN_PLAYERS}-{MAX_PLAYERS}</span>
                        <span>{t('setup.playersCount')}</span>
                    </div>
                    <div className="setup-info-item">
                        <span className="setup-info-value">1-{maxImposters}</span>
                        <span>{t('setup.maxImposters')}</span>
                    </div>
                </div>

                {error && <div className="error-message">{error}</div>}

                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label className="form-label" htmlFor="playersCount">
                            {t('setup.playersCount')}
                        </label>
                        <input
                            id="playersCount"
                            type="number"
                            className="form-input"
                            min={MIN_PLAYERS}
                            max={MAX_PLAYERS}
                            value={playersCount}
                            onChange={(e) => handlePlayersChange(parseInt(e.target.value) || MIN_PLAYERS)}
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label" htmlFor="impostersCount">
                            {t('setup.impostersCount')}
                        </label>
                        <input
                            id="impostersCount"
                            type="number"
                            className="form-input"
                            min={1}
                            max={maxImposters}
                            value={impostersCount}
                            onChange={(e) => setImpostersCount(
                                Math.min(parseInt(e.target.value) || 1, maxImposters)
                            )}
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label" htmlFor="gameLanguage">
                            {t('setup.language')}
                        </label>
                        <select
                            id="gameLanguage"
                            className="form-select"
                            value={gameLanguage}
                            onChange={(e) => setGameLanguage(e.target.value as Language)}
                        >
                            <option value="he">{t('setup.languageHe')}</option>
                            <option value="en">{t('setup.languageEn')}</option>
                        </select>
                    </div>

                    <button
                        type="submit"
                        className="btn btn-primary btn-full btn-large"
                        disabled={isLoading}
                    >
                        {isLoading ? t('common.loading') : t('setup.start')}
                    </button>
                </form>
            </div>
        </div>
    );
}
