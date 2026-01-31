# Undercover - Social Deduction Game

A production-ready web application for a social deduction game inspired by Undercover, featuring:
- **Citizens** receive the real word
- **Imposters** receive a hint related to the word
- Smart word/hint tracking ensures variety across games

## Tech Stack

- **Frontend**: React 18 + TypeScript + Vite
- **Backend**: Python Flask REST API
- **Database**: MongoDB (PyMongo)
- **Authentication**: Google OAuth 2.0 + JWT

## Features

- **Google Sign-In** - No passwords, just sign in with Google
- Multi-language support (Hebrew/English) with RTL/LTR
- Pass-the-phone reveal mechanic for mobile play
- Word exhaustion tracking per user
- Hint rotation per word per user
- Modern dark theme UI
- Mobile-first responsive design

---

## Project Structure

```
Undercover/
├── backend/
│   ├── app/
│   │   ├── __init__.py          # Flask app factory
│   │   ├── config.py            # Configuration
│   │   ├── extensions.py        # MongoDB client
│   │   ├── models/
│   │   │   └── schemas.py       # Validation schemas
│   │   ├── routes/
│   │   │   ├── auth.py          # Google OAuth endpoint
│   │   │   └── game.py          # Game endpoints
│   │   ├── services/
│   │   │   ├── auth_service.py  # Google token verification
│   │   │   ├── game_service.py  # Game logic
│   │   │   └── word_service.py  # Word selection
│   │   └── utils/
│   │       ├── decorators.py    # @jwt_required
│   │       ├── errors.py        # Error handlers
│   │       └── jwt_utils.py     # JWT helpers
│   ├── seed/
│   │   ├── seed_words.py        # Seed script
│   │   ├── words_en.json        # English words
│   │   └── words_he.json        # Hebrew words
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   └── run.py
│
└── frontend/
    ├── public/
    ├── src/
    │   ├── api/
    │   │   └── client.ts        # API client
    │   ├── context/
    │   │   ├── AuthContext.tsx  # Auth state (Google OAuth)
    │   │   └── LanguageContext.tsx
    │   ├── i18n/
    │   │   ├── en.json          # English
    │   │   ├── he.json          # Hebrew
    │   │   └── index.ts
    │   ├── pages/
    │   │   ├── LoginPage.tsx    # Google Sign-In button
    │   │   ├── SetupPage.tsx
    │   │   ├── RevealPage.tsx
    │   │   └── StartPage.tsx
    │   ├── types/
    │   │   └── index.ts
    │   ├── App.tsx
    │   ├── main.tsx
    │   └── index.css
    ├── package.json
    ├── vite.config.ts
    ├── vercel.json
    └── .env.example
```

---

## Google OAuth Setup

Before running the application, you need to set up Google OAuth:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Navigate to **APIs & Services > Credentials**
4. Click **Create Credentials > OAuth client ID**
5. Select **Web application**
6. Add authorized JavaScript origins:
   - `http://localhost:5173` (development)
   - Your production frontend URL
7. Copy the **Client ID**

---

## Local Development Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB 6+ (local or MongoDB Atlas)
- Google Cloud Project with OAuth 2.0 credentials

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your MongoDB URI, JWT secret, and Google Client ID
   ```

5. **Seed the database**:
   ```bash
   cd seed
   python seed_words.py
   ```

6. **Run the server**:
   ```bash
   cd ..
   python run.py
   ```
   
   Backend will be available at `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your API URL and Google Client ID
   ```

3. **Install dependencies**:
   ```bash
   npm install
   ```

4. **Run development server**:
   ```bash
   npm run dev
   ```
   
   Frontend will be available at `http://localhost:5173`

---

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/google` | Authenticate with Google ID token |

**Request Body:**
```json
{
  "id_token": "<google_id_token>"
}
```

**Response:**
```json
{
  "accessToken": "<jwt_token>",
  "user": {
    "id": "string",
    "name": "string",
    "email": "string",
    "picture": "string",
    "defaultLanguage": "he"
  }
}
```

### Game

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/game/start` | Create new game |
| GET | `/api/game/{gameId}/card/{playerNumber}` | Get player's card |
| GET | `/api/game/{gameId}/start-player` | Get starting player |

---

## MongoDB Collections

### users
```javascript
{
  _id: ObjectId,
  googleId: String (unique),
  email: String,
  name: String,
  picture: String,
  defaultLanguage: "he" | "en",
  createdAt: Date,
  lastLoginAt: Date
}
// Index: { googleId: 1 } unique
// Index: { email: 1 }
```

### words
```javascript
{
  _id: ObjectId,
  language: "he" | "en",
  word: String,
  hints: [String],
  active: Boolean
}
// Index: { language: 1, word: 1 } unique
```

### user_word_state
```javascript
{
  _id: ObjectId,
  userId: ObjectId,
  language: String,
  wordId: ObjectId,
  wordUsed: Boolean,
  remainingHintIndexes: [Number],
  createdAt: Date,
  updatedAt: Date
}
// Index: { userId: 1, language: 1, wordId: 1 } unique
// Index: { userId: 1, language: 1, wordUsed: 1 }
```

### games
```javascript
{
  _id: ObjectId,
  userId: ObjectId,
  language: String,
  playersCount: Number,
  impostersCount: Number,
  wordId: ObjectId,
  chosenHintIndex: Number,
  startPlayer: Number,
  roles: [{
    playerNumber: Number,
    role: "citizen" | "imposter"
  }],
  status: "created" | "reveal" | "started" | "finished",
  createdAt: Date
}
```

---

## Deployment

### Backend - Docker

1. **Build the image**:
   ```bash
   cd backend
   docker build -t undercover-api .
   ```

2. **Run with environment variables**:
   ```bash
   docker run -d \
     -e MONGO_URI=mongodb+srv://... \
     -e JWT_SECRET=your-secret-key \
     -e GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com \
     -e CORS_ORIGINS=https://your-frontend-domain.vercel.app \
     -p 5000:5000 \
     undercover-api
   ```

### Frontend - Vercel

1. **Push to GitHub**

2. **Import in Vercel**:
   - Set root directory to `frontend`
   - Add environment variables:
     - `VITE_API_URL`: Your backend URL
     - `VITE_GOOGLE_CLIENT_ID`: Your Google OAuth Client ID

3. **Update Google OAuth settings**:
   - Add your Vercel domain to authorized JavaScript origins

4. **Deploy**

---

## Environment Variables

### Backend (.env)

| Variable | Description | Example |
|----------|-------------|---------|
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017/undercover` |
| `JWT_SECRET` | Secret for JWT signing | Random 32+ char string |
| `JWT_EXPIRATION_HOURS` | Token expiration | `24` |
| `GOOGLE_CLIENT_ID` | Google OAuth Client ID | `xxx.apps.googleusercontent.com` |
| `CORS_ORIGINS` | Allowed origins (comma-separated) | `http://localhost:5173` |

### Frontend (.env)

| Variable | Description | Example |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API URL | `http://localhost:5000` |
| `VITE_GOOGLE_CLIENT_ID` | Google OAuth Client ID | `xxx.apps.googleusercontent.com` |

---

## Game Flow

1. **Sign in with Google** - One-click authentication
2. **Game Setup** - Choose players, imposters, and language
3. **Card Reveal** - Pass-the-phone style reveal for each player
4. **Start Round** - Shows randomly selected starting player

---

## Word/Hint Logic

### Word Selection
- System picks a word the user hasn't seen
- When all words are exhausted, tracking resets
- Each game uses a unique word

### Hint Selection
- Each word has 3-6 hints
- Imposters get a different hint each time the word appears
- When all hints are used, hint tracking resets for that word

---

## Security

- Google ID tokens are verified server-side using Google's public certificates
- JWT tokens include userId, googleId, and email
- All game endpoints require valid JWT authentication
- No passwords are stored - authentication is fully delegated to Google

---

## License

MIT
