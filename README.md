# AWS Account Signup Automation

Automation script for AWS Builder ID account signup through 9router using Playwright Python. This script leverages a temporary email generation API and automates the entire registration process in a headless browser context.

## Features
- Generates temporary email using the custom TempMail API (`bot.valtech.my.id`).
- Automates login and navigation through the 9router dashboard.
- Handles AWS Builder ID registration flow.
- **Advanced Anti-Bot Stealth**: 
  - Randomizes viewport size and sets realistic locale/timezone.
  - Injects JavaScript to spoof `navigator.webdriver` and other automation flags.
  - Simulates human-like mouse movements (hovering, random delays) before clicking.
  - Uses randomized typing speeds (120-300ms) for form filling.
  - Uses DOM injection (`node.click()`) to bypass invisible overlapping elements (like AWS Cookie banners).
- **Interactive Batch Creation**: Prompts the user for the number of accounts to create and runs sequentially with delays to prevent burst detection.
- Automatically polls and fills the OTP for email verification.
- Authorizes OAuth scopes automatically.
- Outputs a clean summary table of generated accounts at the end of the session.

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

Upon starting, the script will prompt you interactively:
```
  💬 Berapa akun AWS yang ingin dibuat? 
```
Enter the number of accounts you wish to generate (e.g., `5`). The script will run Chromium in headful mode (visible UI) by default, executing the signup flow for the specified number of accounts sequentially. A 5-second delay is added between sessions to avoid rate-limiting.

## Workflow Overview
1. **Email Generation**: Initiates a request to the TempMail API to create a temporary email address.
2. **Browser Launch**: Launches a fresh incognito Chromium context with custom stealth arguments (viewport randomization, spoofed navigator properties).
3. **9router Authentication**: Logs into the dashboard and navigates to the Kiro provider page.
4. **AWS Redirection**: Clicks to add an AWS Builder ID, which opens the AWS signup flow in a securely configured context.
5. **Registration**: 
   - Fills in the email and an extracted/capitalized name with randomized typing speed and mouse movements.
   - Polls the `/otp` API endpoint for the verification code.
   - Submits the OTP automatically.
   - Generates and fills a secure password (`A + {email}`).
   - Safely bypasses any floating cookie consent forms using direct DOM clicks.
6. **OAuth**: Clicks "Confirm and continue" and "Allow" to finalize the OAuth process.
7. **Summary Table**: Upon completing the requested number of loops, prints a summary table detailing the status and email of every attempted signup.

## Documentation
For deeper insights into how the TempMail API works, refer to the [API_SPEC.md](API_SPEC.md) file included in this repository.
