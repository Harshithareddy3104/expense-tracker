# Expense Tracker – Personal Finance Management

Track expenses, manage income, set budgets and goals, and understand your finances.

## Live applications

Both versions are deployed separately on Render and use separate application services.

| Version | GitHub branch | Live application |
|---|---|---|
| Normal Expense Tracker | `main` | [Open Normal Expense Tracker](https://expense-tracker-1-k9dn.onrender.com/) |
| Advanced Finance Dashboard | `complete-finance-dashboard` | [Open Advanced Expense Tracker](https://expense-tracker-dashboard-9i1y.onrender.com/) |

**Important:** The advanced version must be connected to its own persistent PostgreSQL database before it can be considered production-ready. Do not use temporary SQLite storage for live user accounts or financial records. The two versions should never share a database unless intentionally configured.

## Normal version features

- Add and manage daily expenses.
- View recorded expense details.
- Organize and track spending.
- Monitor personal expenses.
- Responsive web interface.

## Advanced version features

- User registration and login.
- Expense tracking and dashboard summaries.
- Income management.
- Budget management.
- Savings goals.
- Finance settings.

## Technology stack

- Python and Django
- HTML, CSS and JavaScript
- SQLite for local development
- PostgreSQL for persistent production data
- Render for deployment
- Git and GitHub for version control

## Run locally

1. Clone the repository:

   ```bash
   git clone https://github.com/Harshithareddy3104/expense-tracker.git
   cd expense-tracker
   ```

2. Check out the version you want:

   Normal version:
   ```bash
   git switch main
   ```

   Advanced version:
   ```bash
   git switch complete-finance-dashboard
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv env
   ```

   Windows PowerShell:
   ```powershell
   .\env\Scripts\Activate.ps1
   ```

4. Install dependencies and run migrations:

   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py runserver
   ```

5. Open http://127.0.0.1:8000/ .

## Deployment notes

Each Render service must point to its matching GitHub branch. Configure a different persistent PostgreSQL database for each version if both versions store user or financial data. Keep database URLs and Django secret keys in Render environment variables; never commit them to GitHub.

## Developer

**Harshitha Mittapally**

- GitHub: [Harshithareddy3104](https://github.com/Harshithareddy3104)
- LinkedIn: [Connect with me](https://www.linkedin.com/in/harshitha-mittapally-2bb516325/)
