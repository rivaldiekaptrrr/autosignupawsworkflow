# AWS Account Signup Automation

Automation script for AWS Builder ID account signup through 9router using Playwright Python. This script leverages a temporary email generation API and automates the entire registration process in a headless browser context.

## Features
- Generates temporary email using the custom TempMail API (`bot.valtech.my.id`).
- Automates login and navigation through the 9router dashboard.
- Handles AWS Builder ID registration flow.
- Simulates human-like typing delays to avoid bot detection mechanisms.
- Automatically polls and fills the OTP for email verification.
- Authorizes OAuth scopes automatically.

## Prerequisites
- Python 3.8 or higher.
- Playwright and Requests libraries.

## Installation

1. Navigate to the project directory:
   ```bash
   cd d:\Project\autosignupawsworkflow
   ```

2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install Playwright browser binaries (specifically Chromium):
   ```bash
   playwright install chromium
   ```

## Configuration

The main configuration variables are located at the top of `automation.py`. Ensure they are up-to-date before running the script:
- `NINEROUTER_URL`: The 9router dashboard URL.
- `NINEROUTER_PASSWORD`: Password for 9router.
- `TEMPMAIL_BEARER`: The authentication token for the TempMail API.
- `TELEGRAM_CHAT_ID`: The Telegram group ID for OTP forwarding.
- `TEMPMAIL_DOMAIN`: The temporary email domain (e.g., `a.xunika.uk`).

## Usage

To start the automation process, run the script from your terminal:

```bash
python automation.py
```

The script will run Chromium in headful mode (visible UI) by default, providing console logs for each step of the process.

## Workflow Overview
1. **Email Generation**: Initiates a request to the TempMail API to create a temporary email address.
2. **Browser Launch**: Launches a fresh incognito Chromium context with custom arguments to reduce automation detection.
3. **9router Authentication**: Logs into the dashboard and navigates to the Kiro provider page.
4. **AWS Redirection**: Clicks to add an AWS Builder ID, which opens the AWS signup flow.
5. **Registration**: 
   - Fills in the email and an extracted/capitalized name.
   - Polls the `/otp` API endpoint for the verification code.
   - Submits the OTP automatically.
   - Generates and fills a secure password (`A + {email}`).
6. **OAuth**: Clicks "Confirm and continue" and "Allow" to finalize the OAuth process.

## Documentation
For deeper insights into how the TempMail API works, refer to the [API_SPEC.md](API_SPEC.md) file included in this repository.
