import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useLanguage } from '../context/LanguageContext';
import { gameApi } from '../api/client';

export default function StartPage() {
    const { gameId } = useParams<{ gameId: string }>();
    const navigate = useNavigate();
    const { t } = useLanguage();

    const [startPlayer, setStartPlayer] = useState<number | null>(null);
    const [error, setError] = useState('');
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        const fetchStartPlayer = async () => {
            if (!gameId) return;

            try {
                const result = await gameApi.getStartPlayer(gameId);
                setStartPlayer(result.startPlayer);
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to get start player');
            } finally {
                setIsLoading(false);
            }
        };

        fetchStartPlayer();
    }, [gameId]);

    const handleNewGame = () => {
        navigate('/setup');
    };

    if (isLoading) {
        return (
            <div className="page-container">
                <div className="loading-spinner" />
            </div>
        );
    }

    return (
        <div className="page-container">
            <div className="start-container slide-up">
                <h1 className="card-title">{t('start.title')}</h1>
                <p className="text-secondary mt-md">{t('start.subtitle')}</p>

                {error && <div className="error-message">{error}</div>}

                {startPlayer && (
                    <div className="start-player-card">
                        <p className="start-player-label">{t('start.startingPlayer')}</p>
                        <p className="start-player-number">{startPlayer}</p>
                        <p className="text-secondary text-sm mt-md">
                            {t('start.instructions')}
                        </p>
                    </div>
                )}

                <div className="button-group">
                    <button
                        onClick={handleNewGame}
                        className="btn btn-secondary btn-large"
                    >
                        {t('start.newGame')}
                    </button>
                </div>
            </div>
        </div>
    );
}
