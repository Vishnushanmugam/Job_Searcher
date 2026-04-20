import os
import time
import urllib.parse
import smtplib
from datetime import datetime
from email.message import EmailMessage
import pandas as pd
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURATION ---
# Fetch keywords from .env file and process them into a list
keywords_env = os.getenv("Key_Words", "")
SEARCH_TERMS = [term.strip() for term in keywords_env.split(",") if term.strip()]
EMAIL_SENDER = os.getenv("From_Email")
EMAIL_PASSWORD = os.getenv("Password")
EMAIL_RECEIVER = os.getenv("To_Email")
DB_FILE = "scraped_jobs.xlsx"

# --- 1. LOCAL STORAGE MANAGEMENT ---
def load_existing_jobs():
    if os.path.exists(DB_FILE):
        return pd.read_excel(DB_FILE)
    else:
        # Create schema and save default file if it doesn't exist
        df = pd.DataFrame(columns=[
            'Company_Name', 'Job_Title', 'Experience_Level', 
            'Location', 'Link', 'Platform', 'Date_Captured'
        ])
        save_jobs(df)
        print(f"Created local DB file: {DB_FILE}")
        return df

def save_jobs(df):
    df.to_excel(DB_FILE, index=False)

# --- 2. WEBSCRAPING LOGIC ---
def scrape_linkedin_jobs(search_term):
    scraped_data = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            url = f"https://www.linkedin.com/jobs/search?keywords={search_term.replace(' ', '%20')}&location=Remote&f_TPR=r172800"
            page.goto(url)
            
            # Wait for content
            page.wait_for_timeout(5000)
            
            jobs = page.query_selector_all(".base-card")[:10]
            for job in jobs:
                try:
                    title_elem = job.query_selector(".base-search-card__title")
                    company_elem = job.query_selector(".base-search-card__subtitle")
                    location_elem = job.query_selector(".job-search-card__location")
                    link_elem = job.query_selector(".base-card__full-link")
                    
                    title = title_elem.inner_text().strip() if title_elem else "N/A"
                    company = company_elem.inner_text().strip() if company_elem else "N/A"
                    location = location_elem.inner_text().strip() if location_elem else "N/A"
                    link = link_elem.get_attribute("href") if link_elem else "N/A"
                    
                    # Experience not usually surfaced on search cards
                    experience = "Not Specified"
                    
                    scraped_data.append({
                        'Company_Name': company,
                        'Job_Title': title,
                        'Experience_Level': experience,
                        'Location': location,
                        'Link': link,
                        'Platform': 'LinkedIn',
                        'Date_Captured': datetime.now().strftime("%Y-%m-%d")
                    })
                except Exception:
                    continue
            browser.close()
    except Exception as e:
        print(f"Error scraping LinkedIn for {search_term}: {e}")
        
    return pd.DataFrame(scraped_data)

def scrape_naukri_jobs(search_term):
    scraped_data = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            url = f"https://www.naukri.com/{urllib.parse.quote(search_term)}-jobs?jobAge=2"
            page.goto(url)
            
            # Wait for content to load
            page.wait_for_timeout(5000)
            
            jobs = page.query_selector_all(".srp-jobtuple-wrapper")[:10]
            for job in jobs:
                try:
                    title_elem = job.query_selector(".title")
                    company_elem = job.query_selector(".comp-name")
                    location_elem = job.query_selector(".locWdth")
                    exp_elem = job.query_selector(".expwdth")
                    
                    title = title_elem.inner_text().strip() if title_elem else "N/A"
                    company = company_elem.inner_text().strip() if company_elem else "N/A"
                    location = location_elem.inner_text().strip() if location_elem else "N/A"
                    link = title_elem.get_attribute("href") if title_elem else "N/A"
                    experience = exp_elem.inner_text().strip() if exp_elem else "Not Specified"
                    
                    scraped_data.append({
                        'Company_Name': company,
                        'Job_Title': title,
                        'Experience_Level': experience,
                        'Location': location,
                        'Link': link,
                        'Platform': 'Naukri',
                        'Date_Captured': datetime.now().strftime("%Y-%m-%d")
                    })
                except Exception:
                    continue
            browser.close()
    except Exception as e:
        print(f"Error scraping Naukri for {search_term}: {e}")
        
    return pd.DataFrame(scraped_data)

def scrape_indeed_jobs(search_term):
    scraped_data = []
    try:
        with sync_playwright() as p:
            # Standard bypasses for Indeed bot detection, headless usually triggers captcha
            browser = p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled'])
            context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
            page = context.new_page()
            url = f"https://www.indeed.com/jobs?q={urllib.parse.quote(search_term)}&fromage=1"
            page.goto(url)
            
            page.wait_for_timeout(5000)
            
            jobs = page.query_selector_all(".job_seen_beacon")[:10]
            for job in jobs:
                try:
                    title_elem = job.query_selector(".jobTitle")
                    company_elem = job.query_selector(".companyName")
                    location_elem = job.query_selector(".companyLocation")
                    link_elem = job.query_selector(".jcs-JobTitle")
                    # Experience might be in metadataContainer
                    meta_elem = job.query_selector(".metadataContainer")
                    
                    title = title_elem.inner_text().strip() if title_elem else "N/A"
                    company = company_elem.inner_text().strip() if company_elem else "N/A"
                    location = location_elem.inner_text().strip() if location_elem else "N/A"
                    link = link_elem.get_attribute("href") if link_elem else "N/A"
                    if link and not link.startswith('http'):
                        link = "https://www.indeed.com" + link
                    
                    experience = meta_elem.inner_text().replace('\n', ' ').strip() if meta_elem else "Not Specified"
                    # Clean up experience if it's too long
                    if len(experience) > 30:
                        experience = "From Description"
                    
                    scraped_data.append({
                        'Company_Name': company,
                        'Job_Title': title,
                        'Experience_Level': experience,
                        'Location': location,
                        'Link': link,
                        'Platform': 'Indeed',
                        'Date_Captured': datetime.now().strftime("%Y-%m-%d")
                    })
                except Exception:
                    continue
            browser.close()
    except Exception as e:
        print(f"Error scraping Indeed for {search_term}: {e}")
        
    return pd.DataFrame(scraped_data)

# --- 3. FILTER & COMPILE ---
def process_new_jobs():
    existing_df = load_existing_jobs()
    
    # Run Scrapers for each term
    new_jobs_dfs = []
    
    for term in SEARCH_TERMS:
        print(f"Scraping for: {term}")
        new_jobs_dfs.append(scrape_linkedin_jobs(term))
        new_jobs_dfs.append(scrape_naukri_jobs(term))
        new_jobs_dfs.append(scrape_indeed_jobs(term))
    
    # Combine all scraped
    if not new_jobs_dfs:
        scraped_df = pd.DataFrame()
    else:
        scraped_df = pd.concat(new_jobs_dfs, ignore_index=True)
    
    # Check that NEITHER the link NOR the (title + company) combo exists in our saved Excel database
    existing_links = set(existing_df['Link'].tolist()) if not existing_df.empty else set()
    existing_roles = set(zip(existing_df['Job_Title'], existing_df['Company_Name'])) if not existing_df.empty else set()
    
    new_jobs = []
    for _, row in scraped_df.iterrows():
        if row['Link'] not in existing_links and (row['Job_Title'], row['Company_Name']) not in existing_roles:
            new_jobs.append(row)
            # Add to set so we don't include duplicates within the scraped batch itself
            existing_links.add(row['Link'])
            existing_roles.add((row['Job_Title'], row['Company_Name']))
            
    new_jobs_df = pd.DataFrame(new_jobs, columns=scraped_df.columns) if new_jobs else pd.DataFrame()
    
    if not new_jobs_df.empty:
        # Save updated list
        updated_df = pd.concat([existing_df, new_jobs_df], ignore_index=True)
        save_jobs(updated_df)
        
        # Send Email
        send_email(new_jobs_df)
        print(f"Found and emailed {len(new_jobs_df)} new jobs.")
    else:
        print("No new jobs found.")

# --- 4. EMAIL NOTIFICATION ---
def send_email(new_jobs_df):
    msg = EmailMessage()
    msg['Subject'] = f"Daily QA Job Alert: {len(new_jobs_df)} New Positions"
    msg['From'] = EMAIL_SENDER
    msg['To'] = EMAIL_RECEIVER

    # Build HTML Table
    html_content = f"""
    <html>
        <body>
            <h2>New QA Jobs Discovered ({datetime.now().strftime("%Y-%m-%d")})</h2>
    """

    if 'Platform' not in new_jobs_df.columns:
        new_jobs_df['Platform'] = 'Unknown'

    for platform, platform_df in new_jobs_df.groupby('Platform'):
        html_content += f"<h3>{platform}</h3>"
        html_content += """
            <table border="1" cellpadding="5" style="border-collapse: collapse; margin-bottom: 20px;">
                <tr style="background-color: #f2f2f2;">
                    <th>S.No</th>
                    <th>Job Title</th>
                    <th>Company</th>
                    <th>Experience</th>
                    <th>Location</th>
                    <th>Link</th>
                </tr>
        """
        for idx, (_, row) in enumerate(platform_df.iterrows(), start=1):
            html_content += f"""
                <tr>
                    <td>{idx}</td>
                    <td>{row['Job_Title']}</td>
                    <td>{row['Company_Name']}</td>
                    <td>{row['Experience_Level']}</td>
                    <td>{row['Location']}</td>
                    <td><a href="{row['Link']}">Apply Here</a></td>
                </tr>
            """
        html_content += """
            </table>
        """

    html_content += """
        </body>
    </html>
    """
    
    msg.add_alternative(html_content, subtype='html')

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
        smtp.send_message(msg)

if __name__ == "__main__":
    process_new_jobs()
