import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import LoginPage from './pages/LoginPage'
import SetupPage from './pages/SetupPage'
import RevealPage from './pages/RevealPage'
import StartPage from './pages/StartPage'

function App() {
    const { isAuthenticated, isLoading } = useAuth()

    if (isLoading) {
        return (
            <div className="loading-screen">
                <div className="loading-spinner" />
            </div>
        )
    }

    return (
        <Routes>
            <Route
                path="/login"
                element={isAuthenticated ? <Navigate to="/setup" /> : <LoginPage />}
            />
            <Route
                path="/setup"
                element={isAuthenticated ? <SetupPage /> : <Navigate to="/login" />}
            />
            <Route
                path="/reveal/:gameId"
                element={isAuthenticated ? <RevealPage /> : <Navigate to="/login" />}
            />
            <Route
                path="/start/:gameId"
                element={isAuthenticated ? <StartPage /> : <Navigate to="/login" />}
            />
            <Route path="*" element={<Navigate to={isAuthenticated ? "/setup" : "/login"} />} />
        </Routes>
    )
}

export default App
