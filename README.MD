# Hyperlocal Air Quality Health Risk Translator

A full-stack, hackathon-ready web app that fetches air-quality data and converts it into personalized, simple health guidance.

## Features
- Real-time AQI advisory from PM2.5, NO2, and O3
- Personalized recommendations by age group and condition
- NLP query system with rule-based intent detection fallback
- Voice input with Web Speech API and text-to-speech output
- Leaflet heatmap-style nearby pollution visualization
- 24-hour AQI forecast chart with best outdoor hour
- Smart alerts based on user sensitivity
- FastAPI backend + React Vite frontend

## Backend setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Frontend setup
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Frontend env
```bash
VITE_API_BASE_URL=http://localhost:8000
```

## Sample API request
```bash
curl -X POST http://localhost:8000/advisory/query \
  -H "Content-Type: application/json" \
  -d '{
    "location": {"city": "Delhi", "country_code": "IN"},
    "profile": {"age_group": "elderly", "health_condition": "heart_disease"},
    "query": "Can I exercise today?"
  }'
```

## Evaluation notes
- Advisory accuracy uses pollutant sub-index mapping and CPCB-style bands.
- Personalization changes responses for children, elderly users, asthma, and heart disease.
- Forecast uses a 3-point moving average with RMSE displayed for transparency.
- API failure handling returns user-friendly error messages.

## Deployment
- Frontend: Vercel or Netlify
- Backend: Render, Railway, or Fly.io
- Set `VITE_API_BASE_URL` in deployment
- Update backend CORS origins for the deployed frontend origin