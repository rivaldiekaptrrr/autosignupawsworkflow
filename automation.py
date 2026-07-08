#!/usr/bin/env python3
"""
AWS Account Signup Automation via 9Router OAuth
Using Playwright Python (Stable & Mature)

Workflow:
1. Generate email via TempMail API
2. Login to 9router
3. Navigate to Kiro provider
4. Click Add → AWS Builder ID
5. Extract device URL
6. Open device URL in FRESH incognito context
7. Fill signup form (email, name, OTP, password)
8. Approve OAuth
"""

import asyncio
import random
from playwright.async_api import async_playwright
import requests
import time
import re
from datetime import datetime

# Configuration
NINEROUTER_URL = "http://9router.valtech.my.id"
NINEROUTER_PASSWORD = "Aldiputra@00"
TEMPMAIL_BEARER = "hermes-secret-key-2026"
TELEGRAM_CHAT_ID = "-1004341867952"
TEMPMAIL_DOMAIN = "a.xunika.uk"
OTP_API = "https://bot.valtech.my.id/otp"


def log(message):
    """Timestamped logging"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"[{timestamp}] {message}")

def generate_email():
    """Generate temporary email via TempMail API"""
    log("Generating temporary email...")
    
    headers = {"Authorization": f"Bearer {TEMPMAIL_BEARER}"}
    payload = {
        "action": "generate",
        "telegram_chat_id": TELEGRAM_CHAT_ID,
        "domain": TEMPMAIL_DOMAIN
    }
    
    try:
        response = requests.post(OTP_API.replace("/otp", "/generate"), json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if data.get("success"):
            email = data.get("email")
            log(f"✅ Email generated: {email}")
            return email
        else:
            log(f"❌ TempMail API error: {data}")
            return None
    except Exception as e:
        log(f"❌ Failed to generate email: {e}")
        return None

def extract_name_from_email(email):
    """Extract and capitalize name from email username"""
    username = email.split("@")[0]
    # Remove digits and make lowercase
    name_part = re.sub(r'\d+', '', username).lower()
    
    # Mini database of common first names used by email generators
    # Sorted generally by likelihood or just a broad collection
    common_first_names = [
        "james", "john", "robert", "michael", "william", "david", "richard", "joseph", "thomas", "charles",
        "mary", "patricia", "linda", "barbara", "elizabeth", "jennifer", "maria", "susan", "margaret", "dorothy",
        "zoey", "leah", "janice", "denise", "philip", "stewart", "christopher", "daniel", "paul", "mark", "donald",
        "george", "kenneth", "steven", "edward", "brian", "ronald", "anthony", "kevin", "jason", "matthew", "gary",
        "timothy", "jose", "larry", "jeffrey", "frank", "scott", "eric", "stephen", "andrew", "raymond", "gregory",
        "joshua", "jerry", "dennis", "walter", "patrick", "peter", "harold", "douglas", "henry", "carl", "arthur",
        "ryan", "roger", "joe", "juan", "jack", "albert", "jonathan", "justin", "terry", "gerald", "keith", "samuel",
        "lisa", "nancy", "karen", "betty", "helen", "sandra", "donna", "carol", "ruth", "sharon", "michelle", "laura",
        "sarah", "kimberly", "deborah", "jessica", "shirley", "cynthia", "angela", "melissa", "brenda", "amy", "anna",
        "rebecca", "virginia", "kathleen", "pamela", "martha", "debra", "amanda", "stephanie", "carolyn", "christine",
        "marie", "janet", "catherine", "frances", "ann", "joyce", "diane", "alice", "julie", "heather", "teresa",
        "olivia", "emma", "charlotte", "amelia", "ava", "sophia", "isabella", "mia", "evelyn", "harper", "liam", "noah",
        "oliver", "elijah", "lucas", "mason", "logan", "ethan", "aiden", "jackson", "lucy", "ruby", "grace", "chloe"
    ]
    
    # Sort by length descending to match longer names first (e.g. "christopher" before "chris")
    common_first_names.sort(key=len, reverse=True)
    
    # Try to find a matching first name
    for first in common_first_names:
        if name_part.startswith(first):
            last = name_part[len(first):]
            if last:  # Pastikan masih ada sisa untuk nama belakang
                return f"{first.capitalize()} {last.capitalize()}"
            break
            
    # Fallback: Asumsi pemisahan jika tidak ada di kamus.
    # Kita cari titik tengah kata, lalu mencari huruf vokal terdekat untuk membelah
    if len(name_part) > 4:
        mid = len(name_part) // 2
        split_index = mid
        vowels = "aeiouy"
        
        # Cari huruf vokal terdekat dari tengah ke kiri dan kanan
        for i in range(len(name_part)):
            idx_left = mid - i
            if idx_left > 1 and name_part[idx_left-1] in vowels:
                split_index = idx_left
                break
            idx_right = mid + i
            if idx_right < len(name_part) - 2 and name_part[idx_right-1] in vowels:
                split_index = idx_right
                break
                
        if 1 < split_index < len(name_part) - 1:
            first = name_part[:split_index]
            last = name_part[split_index:]
            return f"{first.capitalize()} {last.capitalize()}"
            
    # Jika gagal juga (kata terlalu pendek)
    return name_part.capitalize()

def generate_password(email):
    """Generate password: A + full email"""
    return f"A{email}"

async def retry_with_refresh(page, action_fn, description, max_retries=3, post_refresh_fn=None):
    """
    Menjalankan action_fn. Jika gagal, refresh halaman dan coba lagi (maks 3x).
    - post_refresh_fn: fungsi async opsional yang dijalankan SETELAH refresh.
    """
    for attempt in range(1, max_retries + 1):
        try:
            return await action_fn()
        except Exception as e:
            if attempt < max_retries:
                log(f"⚠️  [{description}] Gagal (attempt {attempt}/{max_retries}), refresh halaman...")
                await page.reload(wait_until='domcontentloaded')
                import asyncio
                await asyncio.sleep(2)
                if post_refresh_fn:
                    await post_refresh_fn()
            else:
                log(f"❌ [{description}] Gagal setelah {max_retries}x percobaan. Membatalkan...")
                raise e

async def main():
    log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    log("AWS ACCOUNT SIGNUP AUTOMATION - PLAYWRIGHT")
    log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    # Step 0: Generate email and credentials
    email = generate_email()
    if not email:
        log("❌ Cannot proceed without email")
        log("⚠️  TempMail API timeout - check bot.valtech.my.id status")
        return
    
    full_name = extract_name_from_email(email)
    password = generate_password(email)
    
    log(f"📋 Credentials prepared:")
    log(f"   Email: {email}")
    log(f"   Name: {full_name}")
    log(f"   Password: {password}")
    
    async with async_playwright() as p:
        # Launch browser in FRESH incognito context
        log("🌐 Launching Chromium with fresh incognito context...")
        
        # Randomize viewport slightly so fingerprint isn't identical every run
        viewport_w = random.randint(1280, 1920)
        viewport_h = random.randint(768, 1080)
        
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-infobars',
                '--disable-notifications',
                '--disable-extensions',
                '--disable-popup-blocking',
                '--start-maximized',
                '--lang=en-US,en;q=0.9',
            ]
        )
        
        # Helper: human-like random delay (bukan selalu delay yang sama)
        async def human_delay(min_s=0.5, max_s=2.0):
            await asyncio.sleep(random.uniform(min_s, max_s))
        
        # Helper: simulasi gerakan mouse sebelum klik (agar tidak langsung teleport)
        async def human_move_and_click(locator):
            box = await locator.bounding_box()
            if box:
                # Gerak ke titik acak di area elemen, bukan tepat tengahnya
                target_x = box['x'] + random.uniform(box['width'] * 0.3, box['width'] * 0.7)
                target_y = box['y'] + random.uniform(box['height'] * 0.3, box['height'] * 0.7)
                await page.mouse.move(target_x - random.randint(40, 80), target_y - random.randint(5, 20))
                await human_delay(0.1, 0.3)
                await page.mouse.move(target_x, target_y)
                await human_delay(0.05, 0.15)
            # Gunakan DOM click untuk memastikan tombol asli yang tertekan, 
            # bukan banner/elemen transparan yang menimpanya.
            await locator.evaluate("node => node.click()")
        

        # Context 1: TANPA proxy - untuk login 9router (server internal)
        context = await browser.new_context(
            viewport={'width': viewport_w, 'height': viewport_h},
            locale='en-US',
            timezone_id='America/New_York',
        )
        
        # Inject JS untuk menyembunyikan tanda-tanda Playwright/automation
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
            Object.defineProperty(navigator, 'platform', { get: () => 'Win32' });
            window.chrome = { runtime: {} };
        """)
        
        page = await context.new_page()

        
        try:
            # Step 1: Navigate to 9router
            log(f"🔗 Navigating to {NINEROUTER_URL}...")
            async def step1():
                await page.goto(NINEROUTER_URL, wait_until='domcontentloaded')
                await asyncio.sleep(2)
            await retry_with_refresh(page, step1, "Step 1: Navigate to 9router")
            log("✅ Page loaded")
            
            # Step 2: Login to 9router
            log("🔐 Logging in to 9router...")
            async def step2():
                await page.fill("input[type='password']", NINEROUTER_PASSWORD)
                await page.click("button[type='submit']")
                await asyncio.sleep(3)
            await retry_with_refresh(page, step2, "Step 2: Login to 9router")
            log("✅ Login submitted")
            
            # Step 3: Navigate to Kiro page
            log("🔗 Navigating to Kiro provider page...")
            kiro_url = f"{NINEROUTER_URL}/dashboard/providers/kiro"
            async def step3():
                await page.goto(kiro_url, wait_until='domcontentloaded')
                await asyncio.sleep(3)
            await retry_with_refresh(page, step3, "Step 3: Navigate to Kiro page")
            log(f"✅ At {kiro_url}")
            
            # Step 4: Scroll to reveal Add button
            log("📜 Scrolling down to reveal Add button...")
            async def scroll_down():
                for i in range(5):
                    # Randomize scroll amount agar tidak terlihat seperti robot
                    await page.evaluate(f"window.scrollBy(0, {random.randint(200, 400)})")
                    await asyncio.sleep(random.uniform(0.2, 0.5))
            await scroll_down()
            
            # Step 5: Click Add button
            log("🔍 Finding and clicking Add button...")
            async def step5():
                add_button = page.locator("button:has-text('Add')").first
                await add_button.click()
                await asyncio.sleep(2)
            await retry_with_refresh(page, step5, "Step 5: Click Add button", post_refresh_fn=scroll_down)
            log("✅ Add button clicked")
            
            # Step 6: Click AWS Builder ID
            # AWS tab akan dibuka di context BARU dengan proxy
            log("🔍 Finding and clicking AWS Builder ID (waiting for new tab)...")
            
            # Buat context baru untuk tab AWS + stealth settings
            aws_context_kwargs = {
                'viewport': {'width': viewport_w, 'height': viewport_h},
                'locale': 'en-US',
                'timezone_id': 'America/New_York',
            }
            aws_context = await browser.new_context(**aws_context_kwargs)
            
            # Terapkan stealth script yang sama ke context AWS
            await aws_context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                Object.defineProperty(navigator, 'platform', { get: () => 'Win32' });
                window.chrome = { runtime: {} };
            """)
            aws_page = await aws_context.new_page()
            
            # Klik tombol AWS Builder ID dari context 9router untuk mendapatkan URL-nya
            async with context.expect_page() as new_page_info:
                aws_button = page.locator("text=AWS Builder ID").first
                for attempt in range(1, 4):
                    try:
                        await aws_button.click(timeout=10000)
                        break
                    except Exception as e:
                        if attempt < 3:
                            log(f"⚠️  [Step 6: Click AWS Builder ID] Gagal klik (attempt {attempt}/3), mencoba lagi...")
                            await asyncio.sleep(2)
                        else:
                            raise e
            
            # Ambil URL dari tab yang dibuka 9router, lalu navigasikan aws_page ke URL tersebut
            original_aws_tab = await new_page_info.value
            await original_aws_tab.wait_for_load_state('domcontentloaded')
            aws_url = original_aws_tab.url
            await original_aws_tab.close()  # Tutup tab asli, kita pakai tab proxy
            
            log("✅ AWS Builder ID clicked, membuka di tab proxy...")
            await aws_page.goto(aws_url, wait_until='domcontentloaded')
            
            # Gunakan aws_page sebagai page aktif
            page = aws_page

            
            # Step 7: Extract user code from URL for logging
            user_code_match = re.search(r'user_code=([A-Z0-9\-]+)', page.url)
            if user_code_match:
                user_code = user_code_match.group(1)
                log(f"   User code: {user_code}")
            else:
                user_code = "UNKNOWN"
                log(f"⚠️  User code not found in URL: {page.url}")
            
            # Step 8: (Omitted because tab is already opened)
            
            # Step 9: Wait for page to render (React SPA)
            log("🔍 Waiting for AWS page to render...")
            async def wait_aws_render():
                await page.wait_for_selector("input[type='email']", timeout=30000)
            
            async def post_refresh_aws():
                await asyncio.sleep(2)
                
            try:
                await retry_with_refresh(page, wait_aws_render, "Step 9: Wait for AWS page to render", post_refresh_fn=post_refresh_aws)
                page_text = await page.content()
                
                if "Authorization requested" in page_text or "Autorisierung" in page_text:
                    log("❌ FAILED: Page shows 'Authorization requested' (device confirmation)")
                    log("   Expected: Email input form for new account signup")
                    log("   This means Playwright also has cached AWS session!")
                    return
                
                log("🎉 SUCCESS! Email input form appeared!")
                log("   This is the NEW ACCOUNT SIGNUP flow!")
                log("")
                log("   Playwright + fresh incognito context BYPASSED the fingerprint lock!")
                log("   Val's hypothesis was correct!")
                log("")
            except Exception as e:
                log("⚠️  Timeout waiting for email input to render setelah retry.")
                log("   AWS might be blocking the headless browser or loading too slowly.")
                page_text = await page.content()
                log(f"   URL: {page.url}")
                log(f"   Content preview: {page_text[:500]}")
                return
            
            # Step 10: Fill email with human-like typing
            log("📝 Step 10: Filling email (human-like typing)...")
            async def step10():
                email_input = page.locator("input[type='email']").first
                # Hover dulu sebelum klik
                await email_input.hover()
                await human_delay(0.3, 0.7)
                await email_input.click()
                await human_delay(0.4, 1.0)  # Jeda setelah klik, seolah sedang 'berpikir'
                await email_input.fill("")
                # Variasi kecepatan mengetik: 120-250ms per karakter
                typing_delay = random.randint(120, 250)
                await email_input.press_sequentially(email, delay=typing_delay)
                await human_delay(0.5, 1.5)  # Jeda setelah selesai mengetik
                
                continue_btn = page.locator("button:has-text('Continue'), button:has-text('Lanjutkan')").first
                await human_move_and_click(continue_btn)
                await human_delay(2.0, 4.0)
                
                # Fallback tekan continue jika macet
                for _ in range(5):
                    if await page.locator("input[type='text']").count() > 0:
                        break # Sudah pindah ke halaman pengisian nama
                    try:
                        if await continue_btn.is_visible(timeout=1000):
                            log("⚠️  Halaman email macet, menekan tombol Continue lagi...")
                            await continue_btn.evaluate("node => node.click()")
                    except Exception:
                        pass
                    await human_delay(1.5, 2.5)
            
            await retry_with_refresh(page, step10, "Step 10: Fill email")
            log("✅ Email submitted")
            
            # Step 11: Fill name with human-like typing
            log("📝 Step 11: Filling name (human-like typing)...")
            
            # Jeda acak sebelum mulai mengisi nama (seperti manusia yang berpikir)
            await human_delay(1.5, 3.5)
            
            async def step11():
                name_input = page.locator("input[type='text']").first
                await name_input.hover()
                await human_delay(0.3, 0.8)
                await name_input.click()
                await human_delay(0.5, 1.2)  # Jeda seolah 'mengingat nama'
                await name_input.fill("")
                # Typing speed bervariasi - manusia tidak selalu mengetik sama cepatnya
                typing_delay = random.randint(150, 300)
                await name_input.press_sequentially(full_name, delay=typing_delay)
                await human_delay(0.8, 2.0)
                
                continue_btn = page.locator("button:has-text('Continue'), button:has-text('Lanjutkan')").first
                await human_move_and_click(continue_btn)
                await human_delay(1.5, 3.0)
                
                # Fallback tekan continue jika macet
                for _ in range(5):
                    # Setelah nama, masuk ke halaman yang menampilkan input OTP
                    if await page.locator("input[autocomplete='one-time-code'], input[data-testid*='otp']").count() > 0:
                        break 
                    try:
                        if await continue_btn.is_visible(timeout=1000):
                            log("⚠️  Halaman nama macet, menekan tombol Continue lagi...")
                            await continue_btn.evaluate("node => node.click()")
                    except Exception:
                        pass
                    await human_delay(1.5, 2.5)

            await retry_with_refresh(page, step11, "Step 11: Fill name")
            log("✅ Name submitted")
            
            # Step 12: Auto-poll OTP via API
            log("🔄 Step 12: Auto-polling OTP via API...")
            log(f"   Endpoint: {OTP_API}?email={email}")
            
            otp_code = None
            headers = {"Authorization": f"Bearer {TEMPMAIL_BEARER}"}
            
            for attempt in range(20):  # Maks 20x percobaan = ~60 detik
                await asyncio.sleep(3)
                try:
                    loop = asyncio.get_running_loop()
                    def fetch_otp():
                        resp = requests.get(OTP_API, params={"email": email}, headers=headers, timeout=10)
                        resp.raise_for_status()
                        return resp.json()
                    
                    data = await loop.run_in_executor(None, fetch_otp)
                    otp_code = data.get("otp")
                    
                    if otp_code:
                        log(f"✅ OTP diterima: {otp_code}")
                        break
                    else:
                        log(f"   ⏳ OTP belum tersedia (attempt {attempt + 1}/20)...")
                except Exception as e:
                    log(f"   ⚠️  Gagal polling OTP: {e}")
            
            if not otp_code:
                log("❌ OTP tidak diterima dalam batas waktu. Membatalkan...")
                return
            
            # Auto-fill OTP ke browser
            log("📝 Mengisi OTP ke form browser...")
            async def step12_otp():
                # Gunakan selector yang sangat spesifik untuk OTP
                otp_inputs = page.locator("input[autocomplete='one-time-code'], input[data-testid*='otp']")
                if await otp_inputs.count() == 0:
                    otp_inputs = page.locator("input[type='text'], input[type='number']")
                
                count = await otp_inputs.count()
                
                # AWS bisa merender 6 kotak terpisah atau 1 kotak teks panjang
                if count >= 6:
                    log("   Mendeteksi 6 kotak input OTP. Mengisi satu per satu...")
                    for i in range(6):
                            # Fokus dan ketik satu digit ke kotak spesifik
                        await otp_inputs.nth(i).focus()
                        await otp_inputs.nth(i).fill("")
                        await otp_inputs.nth(i).press_sequentially(otp_code[i])
                        await asyncio.sleep(0.05)
                else:
                    log("   Mendeteksi 1 kotak input OTP. Mengisi keseluruhan...")
                    await otp_inputs.first.focus()
                    await otp_inputs.first.fill("")
                    await otp_inputs.first.press_sequentially(otp_code, delay=100)
                
                log("✅ OTP diketik secara akurat")
                await asyncio.sleep(1)
                
                # Submit OTP secara global
                await page.keyboard.press("Enter")
                log("✅ OTP disubmit (menggunakan tombol Enter)")
                await asyncio.sleep(3)
                
                # Mekanisme pencadangan (fallback) jika menggunakan tombol
                try:
                    submit_btn = page.locator("button:has-text('Continue'), button:has-text('Verify'), button:has-text('Lanjutkan'), button:has-text('Submit')").first
                    if await submit_btn.is_visible():
                        log("⚠️  Form masih terbuka, mengklik tombol Submit secara manual...")
                        await submit_btn.evaluate("node => node.click()")
                        await asyncio.sleep(2)
                except Exception:
                    pass

            try:
                await step12_otp()
            except Exception as e:
                log(f"⚠️  Gagal auto-fill OTP: {e}")
                log("   Silakan isi OTP secara manual di browser...")
            
            # Tunggu halaman password muncul dengan fallback
            log("🔍 Menunggu halaman password...")
            try:
                # Polling dan klik tombol submit berulang kali jika masih terlihat di layar
                # AWS terkadang mengabaikan klik pertama (animasi belum selesai, anti-bot, dll)
                for _ in range(15): # 15 iterasi x 3 detik = ~45 detik
                    # 1. Periksa apakah transisi sudah berhasil
                    if await page.locator("input[type='password']").count() > 0:
                        break # Halaman tujuan (password) sudah muncul
                        
                    # 2. Jika belum, periksa tombol-tombol submit/continue di halaman ini
                    try:
                        # PENTING: Jangan pakai button[type='submit'] karena itu juga
                        # mencocokkan tombol tersembunyi di dalam Cookie Consent Overlay AWS!
                        # Gunakan hanya selector berbasis teks yang spesifik untuk form OTP.
                        stuck_btns = page.locator(
                            "button:has-text('Continue'):not(:has-text('Cookie')), "
                            "button:has-text('Verify'):not(:has-text('Cookie')), "
                            "button:has-text('Lanjutkan'):not(:has-text('Cookie'))"
                        )
                        count = await stuck_btns.count()
                        
                        # Loop semua tombol (seringkali ada hidden button untuk mobile/desktop view)
                        for i in range(count):
                            btn = stuck_btns.nth(i)
                            if await btn.is_visible():
                                log("⚠️  Form belum berpindah. Mencoba menekan tombol submit (fallback)...")
                                await btn.evaluate("node => node.click()")
                                break # Klik yang pertama terlihat, lalu lanjut tidur
                    except Exception:
                        pass
                        
                    await asyncio.sleep(3)
                
                # Pastikan input password benar-benar sudah siap diketik
                await page.wait_for_selector("input[type='password']", timeout=5000)
                log("✅ Halaman password terdeteksi")
            except Exception as e:
                log(f"⚠️  Timeout menunggu halaman password")
                page_text = await page.content()
                log(f"   URL saat ini: {page.url}")
                error_texts = await page.locator("[role='alert'], .awsui-alert, .awsui-alert-content, .amplify-alert, [class*='error']").all_text_contents()
                if error_texts:
                    log(f"   Teks Error di layar: {error_texts}")
                await page.screenshot(path="error_password_timeout.png")
                log("📸 Screenshot disimpan ke error_password_timeout.png")
                return
            
            # Step 13: Fill password
            log("📝 Step 13: Filling password...")
            
            # Tunggu secara dinamis hingga kolom password kedua muncul (maksimal 5 detik)
            for _ in range(10):
                count = await page.locator("input[type='password']").count()
                if count >= 2:
                    break
                await asyncio.sleep(0.5)
            
            password_inputs = page.locator("input[type='password']")
            count = await password_inputs.count()
            
            if count >= 2:
                await password_inputs.nth(0).fill(password)
                await password_inputs.nth(1).fill(password)
                log("✅ Password filled in both fields")
                await asyncio.sleep(0.5)
                
                # Klik tombol pertama kali
                continue_btn = page.locator("button:has-text('Continue'), button:has-text('Lanjutkan')").first
                await continue_btn.evaluate("node => node.click()")
                log("✅ Password submitted")
                await asyncio.sleep(3)
                
                # Mekanisme fallback macet setelah submit password
                try:
                    if await continue_btn.is_visible():
                        log("⚠️  Halaman macet setelah isi password. Mengklik ulang tombol...")
                        await continue_btn.evaluate("node => node.click()")
                        await asyncio.sleep(2)
                except Exception:
                    pass
            elif count == 1:
                await password_inputs.nth(0).fill(password)
                log("✅ Password filled in 1 field")
                await asyncio.sleep(0.5)
                
                continue_btn = page.locator("button:has-text('Continue'), button:has-text('Lanjutkan')").first
                await continue_btn.evaluate("node => node.click()")
                log("✅ Password submitted")
                await asyncio.sleep(3)
                
                # Mekanisme fallback macet setelah submit password
                try:
                    if await continue_btn.is_visible():
                        log("⚠️  Halaman macet setelah isi password. Mengklik ulang tombol...")
                        await continue_btn.evaluate("node => node.click()")
                        await asyncio.sleep(2)
                except Exception:
                    pass
            else:
                log(f"⚠️  Expected at least 1 password field, found {count}")
            
            # Step 14: Confirm and allow OAuth
            log("🔐 Step 14: Finalizing OAuth...")
            
            try:
                # Tunggu dan klik "Confirm and continue" (Timeout 30 detik)
                confirm_btn = page.locator("button:has-text('Confirm'), button:has-text('Konfirmasi')").first
                await confirm_btn.click(timeout=30000)
                log("✅ Confirmation clicked")
                await asyncio.sleep(3)
                
                # Tunggu dan klik "Allow access"
                allow_btn = page.locator("button:has-text('Allow'), button:has-text('Izinkan')").first
                await allow_btn.click(timeout=30000)
                log("✅ OAuth allowed")
                await asyncio.sleep(3)
            except Exception as e:
                log("⚠️  Tombol konfirmasi tidak muncul setelah menunggu 30 detik.")
                log("   AWS kemungkinan sudah auto-redirect. Melanjutkan...")
            
            log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
            log("🎉 AWS ACCOUNT SIGNUP COMPLETE!")
            log(f"   Email: {email}")
            log(f"   Password: {password}")
            log(f"   User code: {user_code}")
            log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
            return {"email": email, "password": password, "user_code": user_code}
        
        except Exception as e:
            log(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            log("🧹 Cleaning up...")
            try:
                await aws_context.close()
            except Exception:
                pass
            await context.close()
            await browser.close()
            log("✅ Browser closed")

if __name__ == "__main__":
    print("")
    print("  ╔════════════════════════════════════════╗")
    print("  ║    AWS Account Signup Automation    ║")
    print("  ╚════════════════════════════════════════╝")
    print("")

    # Tanya jumlah akun yang ingin dibuat
    while True:
        try:
            total = int(input("  💬 Berapa akun AWS yang ingin dibuat? "))
            if total < 1:
                print("  ⚠️  Masukkan angka minimal 1.")
                continue
            break
        except ValueError:
            print("  ⚠️  Input tidak valid. Masukkan angka bulat.")

    print(f"")
    print(f"  ▶️  Memulai pembuatan {total} akun...")
    print("")

    results = []  # Menyimpan semua hasil akun

    for i in range(1, total + 1):
        print(f"")
        print(f"  🔄 [ {i}/{total} ] Menjalankan sesi signup...")
        print("")
        result = asyncio.run(main())
        if result:
            results.append({"no": i, "status": "✅ Berhasil", **result})
        else:
            results.append({"no": i, "status": "❌ Gagal", "email": "-", "password": "-", "user_code": "-"})

        # Jeda antar sesi agar tidak dianggap burst request oleh AWS
        if i < total:
            print(f"")
            print(f"  ⏳ Jeda 5 detik sebelum sesi berikutnya...")
            import time
            time.sleep(5)

    # Tampilkan ringkasan semua akun
    print("")
    print("  ╔" + "═" * 55 + "╗")
    print("  ║{:^55}║".format("RINGKASAN HASIL SIGNUP"))
    print("  ╠" + "═" * 55 + "╣")
    print("  ║ {:>2}  {:<12}  {:<35} ║".format("No", "Status", "Email"))
    print("  ╠" + "═" * 55 + "╣")
    for r in results:
        print("  ║ {:>2}  {:<12}  {:<35} ║".format(
            r["no"], r["status"], r["email"][:35]
        ))
    print("  ╚" + "═" * 55 + "╝")
    print("")
    success = sum(1 for r in results if "✅" in r["status"])
    print(f"  Total: {success}/{total} akun berhasil dibuat.")
    print("")