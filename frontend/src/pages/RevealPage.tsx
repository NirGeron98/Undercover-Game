import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { useLanguage } from '../context/LanguageContext';
import { gameApi } from '../api/client';
import type { PlayerCard, PlayerRole } from '../types';

type RevealState = 'waiting' | 'revealed';

export default function RevealPage() {
    const { gameId } = useParams<{ gameId: string }>();
    const navigate = useNavigate();
    const location = useLocation();
    const { t, setLanguage } = useLanguage();

    // Get players count from navigation state or default
    const playersCount = (location.state as { playersCount?: number })?.playersCount || 5;

    const [currentPlayer, setCurrentPlayer] = useState(1);
    const [revealState, setRevealState] = useState<RevealState>('waiting');
    const [cardData, setCardData] = useState<PlayerCard | null>(null);
    const [error, setError] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    const isLastPlayer = currentPlayer > playersCount;

    // Fetch card data for current player
    const fetchCard = useCallback(async () => {
        if (!gameId || currentPlayer > playersCount) return;

        setIsLoading(true);
        setError('');

        try {
            const card = await gameApi.getPlayerCard(gameId, currentPlayer);
            setCardData(card);

            // Update language based on game language
            if (card.language) {
                setLanguage(card.language);
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load card');
        } finally {
            setIsLoading(false);
        }
    }, [gameId, currentPlayer, playersCount, setLanguage]);

    // Fetch card when player changes
    useEffect(() => {
        if (revealState === 'waiting' && currentPlayer <= playersCount) {
            fetchCard();
        }
    }, [currentPlayer, revealState, fetchCard, playersCount]);

    const handleReveal = () => {
        setRevealState('revealed');
    };

    const handleNextPlayer = () => {
        setRevealState('waiting');
        setCardData(null);
        setCurrentPlayer((prev) => prev + 1);
    };

    const handleStartRound = () => {
        if (gameId) {
            navigate(`/start/${gameId}`);
        }
    };

    const getRoleClass = (role: PlayerRole): string => {
        return role === 'citizen' ? 'citizen' : 'imposter';
    };

    // If all players have seen their cards, show start round button
    if (isLastPlayer) {
        return (
            <div className="page-container">
                <div className="reveal-container slide-up">
                    <h1 className="card-title">{t('reveal.title')}</h1>
                    <p className="text-secondary mt-md" style={{ fontSize: '1.25rem' }}>
                        {t('reveal.passPhone')}
                    </p>

                    <div className="word-card" style={{ marginTop: '2rem', marginBottom: '2rem' }}>
                        <p style={{ fontSize: '1.5rem', color: 'var(--color-text-secondary)' }}>
                            ✓ {t('reveal.playerLabel')} {playersCount}
                        </p>
                    </div>

                    <div className="button-group">
                        <button
                            onClick={handleStartRound}
                            className="btn btn-primary btn-large"
                        >
                            {t('reveal.startRound')}
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="page-container">
            <div className="reveal-container slide-up">
                {/* Player Number */}
                <p className="player-label">{t('reveal.playerLabel')}</p>
                <h1 className="player-number">{currentPlayer}</h1>

                {error && <div className="error-message">{error}</div>}

                {/* Card */}
                {revealState === 'waiting' ? (
                    // Hidden card - tap to reveal
                    <div
                        className="word-card hidden"
                        onClick={!isLoading ? handleReveal : undefined}
                        role="button"
                        tabIndex={0}
                        onKeyDown={(e) => e.key === 'Enter' && !isLoading && handleReveal()}
                    >
                        {isLoading ? (
                            <div className="loading-spinner" />
                        ) : (
                            <p className="reveal-hint">{t('reveal.tapToReveal')}</p>
                        )}
                    </div>
                ) : (
                    // Revealed card
                    <div className={`word-card ${cardData ? getRoleClass(cardData.role) : ''}`}>
                        {cardData && (
                            <>
                                <span className={`role-label ${getRoleClass(cardData.role)}`}>
                                    {t(`roles.${cardData.role}`)}
                                </span>
                                <span className="word-text">{cardData.text}</span>
                            </>
                        )}
                    </div>
                )}

                {/* Action Buttons */}
                <div className="button-group">
                    {revealState === 'waiting' ? (
                        <button
                            onClick={handleReveal}
                            className="btn btn-primary btn-large"
                            disabled={isLoading}
                        >
                            {t('reveal.reveal')}
                        </button>
                    ) : (
                        <button
                            onClick={handleNextPlayer}
                            className="btn btn-primary btn-large"
                        >
                            {t('reveal.nextPlayer')}
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
}
