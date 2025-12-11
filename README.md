# 20-Year Anniversary Event Application

A comprehensive Flask-based website for managing a 20-year employee anniversary celebration event.

## Features

- **Authentication**: CWS ID and 4-digit PIN login with CSV-based employee validation
- **Encrypted Voting System**: Rate performances on a 1-10 scale with encrypted storage
- **Polaroid-Style Cards**: Beautiful UI for displaying performances
- **Admin Dashboard**: Manage event content, view rankings with percentile-based metrics
- **QR Code System**: Generate personal QR codes for food verification
- **Food Verification**: 10 verifier accounts for tracking food plate claims
- **Activities Management**: Display and manage game booths and activities
- **20-Year Anniversary Theme**: Celebratory UI with gradient colors and animations

## Installation

1. Create a Python virtual environment:
```bash
python -m venv venv
source venv/Scripts/activate  # Windows
# or
source venv/bin/activate  # Linux/Mac
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables (optional):
```bash
# Create a .env file in the root directory
set FLASK_ENV=development
set SECRET_KEY=your-secret-key
set ENCRYPTION_KEY=your-32-character-encryption-key
set EMPLOYEES_CSV_PATH=data/employees.csv
set ADMIN_CWS_ID=ADMIN
set ADMIN_PIN=0000
```

4. Run the application:

**HTTP (Development):**
```bash
python run.py
```
The application will be available at `http://localhost:5000`

**HTTPS (Required for mobile camera access):**
```bash
# First, generate SSL certificates
python generate_cert.py

# Then run with HTTPS
set USE_HTTPS=True
python run.py
```
Or use the quick script:
```bash
python run_https.py
```

The application will be available at `https://localhost:5000`

**Note:** For mobile device access, HTTPS is required. See `HTTPS_SETUP.md` for detailed instructions.

## Default Credentials

**Admin Account:**
- CWS ID: `ADMIN`
- PIN: `0000`

**Employee Accounts:**
Any CWS ID from `data/employees.csv` (EMP001-EMP030) with any 4-digit PIN

**Verifier Accounts (for QR verification):**
- Verifier IDs: V001 to V010
- PINs: 1001 to 1010 respectively

## Project Structure

```
anniversary-app/
├── app/
│   ├── routes/              # Blueprint routes
│   │   ├── auth.py         # Login/logout
│   │   ├── main.py         # Home page
│   │   ├── voting.py       # Performance voting
│   │   ├── activities.py    # Things to do
│   │   ├── admin.py        # Admin panel
│   │   └── qr_verify.py    # QR verification
│   ├── static/
│   │   ├── css/            # Stylesheets
│   │   └── js/             # JavaScript
│   ├── templates/          # Jinja2 templates
│   ├── __init__.py         # App factory
│   ├── models.py           # Database models
│   └── encryption.py       # Encryption utilities
├── data/
│   └── employees.csv       # Employee database
├── config.py               # Configuration
├── run.py                  # Entry point
└── requirements.txt        # Dependencies
```

## Security Features

- **Encrypted Voting Data**: All voting ratings are encrypted using Fernet symmetric encryption
- **Encrypted QR Codes**: User information in QR codes is encrypted
- **Session Management**: Secure Flask-Login integration with session timeout
- **Input Validation**: All user inputs are validated server-side
- **Database**: SQLite with SQLAlchemy ORM

## Admin Features

- **Content Management**: Add/edit/delete agenda items, performances, and activities
- **Performance Rankings**: View percentile-based ranking of performances
- **Visibility Toggle**: Control which performances are visible for voting
- **Statistics Dashboard**: View total votes, food served, and user count

## Database Models

- **User**: Employee accounts with admin flag
- **AgendaItem**: Event schedule
- **Performance**: Performances/acts for voting (with visibility control)
- **Vote**: Encrypted user ratings
- **Activity**: Game booths and activities
- **Verifier**: Food verification accounts
- **FoodLog**: Food verification records

## API Endpoints

### Authentication
- `GET/POST /auth/login` - Login page
- `GET /auth/logout` - Logout

### Main Pages
- `GET /` - Home/landing
- `GET /home` - Home page with agenda
- `GET /voting/` - Voting page
- `GET /activities/` - Activities page

### QR System
- `GET /qr/login` - Verifier login
- `GET /qr/scanner` - QR scanner page
- `GET /qr/generate` - Generate personal QR code

### Admin
- `GET /admin/` - Admin panel
- `GET /admin/dashboard` - Rankings dashboard
- Various API endpoints for CRUD operations

## Customization

### Change Admin Credentials
Edit in `config.py` or environment variables:
```python
ADMIN_CWS_ID = 'ADMIN'
ADMIN_PIN = '0000'
```

### Change Employees CSV Path
```python
EMPLOYEES_CSV_PATH = 'path/to/your/employees.csv'
```

### Update Encryption Key
Set a 32-byte encryption key in environment:
```bash
set ENCRYPTION_KEY=your-32-character-encryption-key!
```

## Performance Ranking System

Rankings are calculated using a percentile-based model:
1. Calculate average rating for each performance
2. Sort performances by average rating (descending)
3. Calculate percentile as: (rating / max_rating) * 100

This ensures fair ranking even with different vote counts.

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## License

This project is created for the 20-Year Anniversary Employee Event.

## Support

For issues or questions, contact the event organizer.
