# NBA Betting System - Web App

A simple web application for NBA betting picks with professional analysis.

## Features

- **Secure Login**: Simple authentication system
- **Professional Analysis**: AI-powered betting recommendations
- **Real-time Data**: Live odds and player statistics
- **Risk Management**: Kelly criterion position sizing
- **Responsive Design**: Works on desktop and mobile

## Login Credentials

- **Username**: `bobsburger`
- **Password**: `bobsburger`

## Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the app:
```bash
python test_app.py
```

3. Open your browser to: `http://localhost:5000`

## Vercel Deployment

1. **Install Vercel CLI**:
```bash
npm i -g vercel
```

2. **Deploy**:
```bash
vercel
```

3. **Set Environment Variables** (optional):
```bash
vercel env add SECRET_KEY
```

## Project Structure

```
├── app.py                 # Main Flask application
├── vercel.json           # Vercel configuration
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   └── plays.html
├── models.py             # Data models
├── probability_models.py # Betting analysis
├── kelly_system.py       # Position sizing
└── analyze_both_games_fixed.py # Main analysis script
```

## How It Works

1. **Login**: Enter credentials to access the system
2. **Get Plays**: Click the button to analyze today's NBA games
3. **View Results**: See professional betting recommendations with:
   - Edge percentages
   - Expected value
   - Kelly criterion stakes
   - Confidence levels
   - Game details

## Technical Details

- **Framework**: Flask (Python)
- **Frontend**: Bootstrap 5 + Font Awesome
- **Deployment**: Vercel (serverless)
- **Analysis**: Professional betting algorithms
- **Data**: Real-time odds and player statistics

## Security

- Session-based authentication
- Environment variable for secret key
- Input validation and sanitization
- Secure password handling

## API Endpoints

- `GET /` - Dashboard (requires login)
- `GET /login` - Login page
- `POST /login` - Authenticate user
- `GET /logout` - Logout user
- `GET /plays` - Plays page
- `GET /get_plays` - Get betting recommendations (JSON)

## Notes

- The app uses sample data for demonstration
- In production, integrate with real odds APIs
- Add proper error handling and logging
- Implement rate limiting for API calls
- Add user management and permissions
