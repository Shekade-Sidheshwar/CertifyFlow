# CertifyFlow

🚀 Overview
CertifyFlow transforms manual certificate distribution into an efficient, automated digital workflow. Process thousands of certificates in minutes with real-time tracking, automated email delivery, and secure verification systems.

## 🐳 Quick Start with Docker

**Run with a single command - no setup required!**

```bash
docker compose up
```

That's it! The application will be available at **http://localhost:5000**

### Default Login Credentials
- **Email:** `admin@certifyflow.com`
- **Password:** `admin123`

> ⚠️ **Important:** Change the default password after first login!

### Requirements
- [Docker](https://docs.docker.com/get-docker/) (includes Docker Compose)

### Optional: Custom Configuration

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` to customize:
   - Database credentials
   - Email settings (for sending certificates)
   - Secret key for sessions

### Docker Commands

| Command | Description |
|---------|-------------|
| `docker compose up` | Start the application |
| `docker compose up -d` | Start in background (detached) |
| `docker compose down` | Stop the application |
| `docker compose down -v` | Stop and remove all data |
| `docker compose logs -f` | View logs |
| `docker compose build --no-cache` | Rebuild after changes |

### Email Configuration (Optional)

To enable email sending, set these in your `.env` file:
```
MAIL_EMAIL=your-email@gmail.com
MAIL_PASSWORD=your-gmail-app-password
```

For Gmail, [create an App Password](https://myaccount.google.com/apppasswords) instead of using your regular password.

---

✨ Features

🎯 Core Functionality

Bulk Certificate Generation - Process Excel/CSV files with student data
Automated Email Delivery - Send certificates with PDF attachments
Real-time Dashboard - Monitor progress with live statistics
Certificate Verification - Public verification system with unique IDs
Template Management - Customizable certificate designs
Admin Management - Comprehensive user and data management

🔧 Advanced Features

Background Processing - Multi-threaded processing for large datasets
Email Tracking - Real-time delivery status and failure logs
PDF Generation - High-quality certificate creation with ReportLab
Responsive Design - Works seamlessly across all devices
Secure Authentication - Protected admin panel with session management


🛠️ Tech Stack

Backend

Python 3.8+ - Core programming language
Flask - Web framework
MySQL - Database management
Pandas - Excel data processing
ReportLab - PDF generation
PyPDF2 - PDF manipulation


Frontend

HTML5 - Markup
CSS3 - Styling with Bootstrap 5
JavaScript - Client-side functionality
Bootstrap 5 - Responsive UI framework
Jinja2 - Templating engine

Services & APIs

SMTP/Gmail API - Email delivery
MySQL Connector - Database operations
Werkzeug - Security and utilities

