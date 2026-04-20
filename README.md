# Automated QA Job Scraper

This is an automated Python script that scrapes job boards (LinkedIn, Naukri, and Indeed) for QA positions based on customized search terms. It checks for new listings, permanently saves them to a local Excel database (`scraped_jobs.xlsx`) formatted cleanly, limits duplicates, and emails a segregated, structured notification summary to your email address!

## Key Features

- 🕵️‍♂️ **Multi-Platform:** Checks LinkedIn, Naukri, and Indeed simultaneously.
- 🗂️ **Database Persistence:** Never receive the exact same job twice. Checks against a living Excel Database.
- 📧 **Automated Emails:** Delivers a neat HTML email where jobs are categorized per-platform automatically.
- ⚙️ **Configurable:** Job titles and parameters are configurable directly in your `.env` settings.

---

## Prerequisites (Download & Installs)

1. **Python 3.x**: Ensure you have Python installed. You can download it from [python.org](https://www.python.org/downloads/) or via Homebrew (`brew install python3` on Mac).
2. **Gmail Account with App Passwords**: Your script uses a Gmail account to send out the final summaries. Standard passwords will not work; you **must** generate a 16-character App Password. 
   - Go to your Google Account > Security > 2-Step Verification > App Passwords.

---

## 🛠️ Step-by-Step Setup

### 1. Install Required Python Packages
Open your terminal, navigate to this folder, and run the following command to download all required data-handling and web-scraping libraries:

```bash
pip3 install pandas playwright python-dotenv openpyxl
```
*(Note: `openpyxl` is required by `pandas` to interact with your Excel files!)*

### 2. Download Playwright Browser Binaries
Playwright uses its own fast, headless browsers to evade bot-detection parameters. You must command Playwright to download these browser cores:

```bash
playwright install
```
*(Or optionally `python3 -m playwright install`)*

### 3. Setup your Environment Variables (`.env`)
Make sure your `.env` file (located in this folder) has the following parameters fully filled in. Do not use quotes around the App Password.

```env
From_Email=youremail@gmail.com
To_Email=receiver_email@gmail.com
Password=your_16_digit_app_password

Key_Words="QA,Testing,Manual testing,Web testing,Website testing,Software Testing"
```
*💡 **Tip:** You can change or add as many comma-separated terms as you want in `Key_Words` without needing to modify the Python code.*

---

## 🚀 Running the Bot

### Manual Execution
Navigate to the folder in your terminal and run the main script directly:
```bash
cd /path/to/this/Test_folder
python3 playwright_job_bot.py
```

### Automatic Execution (Mac)
If you want to automate this to run entirely in the background, you can use the built-in Mac `crontab`.

1. Open terminal and type `crontab -e`
2. Press the `i` key to enter interaction mode.
3. Add the following command to have it run every day at 9:00 AM:
```bash
0 9 * * * cd /Users/vishnu/Downloads/Test_folder && /usr/bin/env python3 playwright_job_bot.py
```
*(Make sure to use the absolute path to your python3 environment if you utilize virtual envs!)*
4. Press `Esc` then type `:wq` to save and exit.

Depending on your Mac permissions, keep in mind `cron` might need "Full Disk Access" under your computer's Security & Privacy settings to freely edit the database!
