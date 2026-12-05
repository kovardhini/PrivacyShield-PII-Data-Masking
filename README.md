# PrivacyShield-PII-Data-Masking
A rule-based, role-based dynamic data masking system for protecting sensitive banking information without modifying original database records. 4.
# 🛡️ PrivacyShield
### Smart Data Masking System for PII Protection

## 📌 Overview
PrivacyShield is a role-based data protection system designed to secure sensitive Personally Identifiable Information (PII) in banking environments.

It detects sensitive customer information and dynamically masks data according to employee access permissions without modifying the original database records.

## 🎯 Key Features
- **PII Detection:** Identifies sensitive information such as email, phone, Aadhaar, PAN and account numbers.
- **Role-Based Access Control:** Supports Support Staff, Analyst, Auditor and Admin roles.
- **Dynamic Data Masking:** Full masking, partial masking, hidden fields and HMAC-SHA256 pseudonymization.
- **Employee Authentication:** Secure password hashing using bcrypt.
- **Login Protection:** Temporary lockout after repeated failed login attempts.
- **Audit Logging:** Records employee access activities.
- **Security Analytics:** Displays customer, transaction, employee and audit statistics.
- **Report Export:** Download audit records in CSV and Excel formats.

## 🏗️ Technology Stack
- Python
- Streamlit
- PostgreSQL
- SQLAlchemy
- Pandas
- bcrypt
- HMAC-SHA256

## 🗄️ Database
The project uses a synthetic banking dataset containing nine related tables:

1. Branches
2. Employees
3. Customers
4. KYC
5. Accounts
6. Cards
7. Transactions
8. Support Tickets
9. Login Events

The demonstration database contains approximately 1,000 customers and 100,000 transactions.

All generated customer data is fictional.

## 👥 Access Control

| Role | Access |
|---|---|
| Support Staff | Limited customer information |
| Analyst | Financial analysis with restricted PII |
| Auditor | Masked PII and audit records |
| Admin | Full data access |

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/kovardhini/PrivacyShield-PII-Data-Masking.git
cd PrivacyShield-PII-Data-Masking
```

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables in `.env`:

```env
PRIVACYSHIELD_SECRET=your_generated_secret
DATABASE_URL=your_postgresql_connection_url
```

Generate the synthetic database if needed:

```bash
python3 src/generate_data.py
```

For PostgreSQL, create the database and run the migration script once:

```bash
createdb privacyshield
python3 src/migrate_to_postgres.py
```

Create the authentication table and initial Admin account:

```bash
python3 -c "from src.auth import create_auth_table; create_auth_table()"
python3 create_admin.py
```

Launch the application:

```bash
streamlit run app.py
```

## 🧪 Testing

Run the automated tests:

```bash
python3 -m unittest test_privacyshield.py -v
python3 -m unittest test_security.py -v
```

## 🔐 Security Notes
- Original database records remain unchanged during masking.
- Passwords are stored using bcrypt hashes.
- HMAC-SHA256 uses a secret environment key.
- Environment secrets and local database files should never be committed to GitHub.
- This is a hackathon prototype, not a production-certified banking security solution.

## 👩‍💻 Project
**PrivacyShield – Smart Data Masking System for PII Protection**

Developed for the ZENITH 2K26 hackathon.
