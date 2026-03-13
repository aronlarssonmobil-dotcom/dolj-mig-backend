# Spårlös Backend

FastAPI-backend för Spårlös — automatiserade GDPR-borttagningsförfrågningar.

## Köra lokalt

```bash
cd backend
pip install -r requirements.txt
python main.py
```

API:et startar på http://localhost:8000
Swagger-docs: http://localhost:8000/docs

## Miljövariabler (.env)

```
JWT_SECRET=byt-ut-detta-i-produktion
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=din@email.se
SMTP_PASS=ditt-app-lösenord
FROM_EMAIL=noreply@sparlös.se
DB_PATH=sparlös.db
```

## Flöde

1. `POST /auth/bankid/init` → få session_id + QR-kod
2. Användaren autentiserar med BankID-appen
3. `POST /auth/bankid/verify` → få JWT-token + användardata
4. `GET /scan/results` → se var användarens data finns
5. `POST /removal/start` → skicka GDPR-förfrågningar till alla sajter
6. `GET /removal/status` → följ upp status per sajt

## Sajter som täcks

- Eniro (gdpr@eniro.com)
- Hitta.se
- Ratsit (kundservice@ratsit.se) — svår, hävdar YGL
- Mr Koll / Nusvar (hej@nusvar.se)
- Merinfo (info@merinfo.se)
- Birthday.se (info@birthday.se)
- Upplysning.se
- Allabolag.se
- Företagsfakta
- Vem bor här

## Produktion: BankID-integration

Ersätt mock i `/auth/bankid/init` och `/auth/bankid/verify` med ZignSec API:
- Registrera på zsignec.com
- Få API-nyckel
- Byt ut mock-koden mot deras SDK (finns för Python)
- Kostnad: ~1-2 kr/transaktion
