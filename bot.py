import requests
import time
import json
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct
import secrets
import random
from colorama import Fore, Style, init
from datetime import datetime

# Initialize colorama
init(autoreset=True)

# Enable unaudited HD wallet features
Account.enable_unaudited_hdwallet_features()

# Random User Agents pool
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:132.0) Gecko/20100101 Firefox/132.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:131.0) Gecko/20100101 Firefox/131.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
]

# Chrome versions for sec-ch-ua
CHROME_VERSIONS = [
    '"Chromium";v="131", "Not_A Brand";v="24", "Google Chrome";v="131"',
    '"Chromium";v="130", "Not?A_Brand";v="99", "Google Chrome";v="130"',
    '"Chromium";v="129", "Not=A?Brand";v="8", "Google Chrome";v="129"',
]

# Platform options
PLATFORMS = [
    '"Windows"',
    '"macOS"',
    '"Linux"'
]

# Accept-Language variations
LANGUAGES = [
    "en-US,en;q=0.9",
    "en-US,en;q=0.9,id;q=0.8",
    "en-GB,en;q=0.9",
    "en-US,en;q=0.9,ja;q=0.8",
    "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
]

def print_banner():
    print(f"\n{Fore.CYAN}{'=' * 60}")
    print(f"{Fore.CYAN}          BLOCKSTREET AUTO REFF - BY GIEMDFK")
    print(f"{Fore.CYAN}{'=' * 60}{Style.RESET_ALL}\n")

def log(level, message):
    """Simple logging function"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    if level == "info":
        print(f"{Fore.LIGHTBLACK_EX}[{timestamp}]{Style.RESET_ALL} {Fore.CYAN}[INFO]{Style.RESET_ALL} {message}")
    elif level == "success":
        print(f"{Fore.LIGHTBLACK_EX}[{timestamp}]{Style.RESET_ALL} {Fore.GREEN}[SUCCESS]{Style.RESET_ALL} {message}")
    elif level == "error":
        print(f"{Fore.LIGHTBLACK_EX}[{timestamp}]{Style.RESET_ALL} {Fore.RED}[ERROR]{Style.RESET_ALL} {message}")
    elif level == "warning":
        print(f"{Fore.LIGHTBLACK_EX}[{timestamp}]{Style.RESET_ALL} {Fore.YELLOW}[WARNING]{Style.RESET_ALL} {message}")

def generate_browser_fingerprint():
    """Generate unique browser fingerprint for each account"""
    user_agent = random.choice(USER_AGENTS)
    sec_ch_ua = random.choice(CHROME_VERSIONS)
    platform = random.choice(PLATFORMS)
    language = random.choice(LANGUAGES)
    
    # Randomize mobile flag
    is_mobile = "?1" if random.random() < 0.1 else "?0"
    
    fingerprint = {
        "user_agent": user_agent,
        "sec_ch_ua": sec_ch_ua,
        "sec_ch_ua_mobile": is_mobile,
        "sec_ch_ua_platform": platform,
        "accept_language": language
    }
    
    return fingerprint

def generate_evm_wallet():
    """Generate new EVM wallet with address and private key"""
    priv = secrets.token_hex(32)
    private_key = "0x" + priv
    acct = Account.from_key(private_key)
    address = acct.address
    return address, private_key

def sign_message_proper(private_key, nonce):
    """Sign message - EXACT format from OKX Wallet"""
    account = Account.from_key(private_key)
    address = account.address
    
    # Get current timestamp
    current_time = time.time()
    
    # Format timestamps
    issued_at = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(current_time))
    millis = int((current_time % 1) * 1000)
    issued_at = f"{issued_at}.{millis:03d}Z"
    
    exp_time = current_time + 120
    expiration_time = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(exp_time))
    exp_millis = int((exp_time % 1) * 1000)
    expiration_time = f"{expiration_time}.{exp_millis:03d}Z"
    
    # Create SIWE message
    message = (
        f"blockstreet.money wants you to sign in with your Ethereum account:\n"
        f"{address}\n\n"
        f"Welcome to Block Street\n\n"
        f"URI: https://blockstreet.money\n"
        f"Version: 1\n"
        f"Chain ID: 10143\n"
        f"Nonce: {nonce}\n"
        f"Issued At: {issued_at}\n"
        f"Expiration Time: {expiration_time}"
    )
    
    # Encode and sign
    encoded_message = encode_defunct(text=message)
    signed_message = account.sign_message(encoded_message)
    
    # Get signature
    signature_hex = signed_message.signature.hex()
    if not signature_hex.startswith('0x'):
        signature_hex = '0x' + signature_hex
    
    return signature_hex, issued_at, expiration_time, address

def solve_turnstile_with_sctg(api_key, site_key, page_url):
    """Solve Turnstile using SCTG API"""
    log("info", "Solving Turnstile captcha...")
    
    submit_url = "https://api.sctg.xyz/in.php"
    submit_params = {
        'key': api_key,
        'method': 'turnstile',
        'sitekey': site_key,
        'pageurl': page_url,
        'json': 1
    }
    
    try:
        response = requests.post(submit_url, data=submit_params)
        result = response.json()
        
        if result.get('status') != 1:
            log("error", f"Failed to submit task: {result.get('request')}")
            return None
        
        captcha_id = result.get('request')
        log("info", f"Task ID: {captcha_id}")
        
        result_url = "https://api.sctg.xyz/res.php"
        
        for i in range(60):
            time.sleep(5)
            
            result_params = {
                'key': api_key,
                'action': 'get',
                'id': captcha_id,
                'json': 1
            }
            
            response = requests.get(result_url, params=result_params)
            result = response.json()
            
            if result.get('status') == 1:
                token = result.get('request')
                log("success", "Captcha solved!")
                return token
            elif result.get('request') == 'CAPCHA_NOT_READY':
                if (i + 1) % 3 == 0:
                    log("info", f"Solving... ({(i+1)*5}s)")
                continue
            else:
                log("error", f"Captcha error: {result.get('request')}")
                return None
        
        log("error", "Captcha timeout")
        return None
        
    except Exception as e:
        log("error", f"Exception: {str(e)}")
        return None

def check_sctg_balance(api_key):
    """Check SCTG account balance"""
    try:
        response = requests.get(f"https://api.sctg.xyz/res.php?key={api_key}&action=getbalance&json=1")
        result = response.json()
        
        if result.get('status') == 1:
            balance = result.get('request')
            log("info", f"SCTG Balance: ${balance}")
            return float(balance)
        else:
            return None
    except:
        return None

def get_sign_nonce(session, fingerprint):
    """Get nonce for signing with unique browser fingerprint"""
    try:
        headers = {
            "accept": "application/json, text/plain, */*",
            "accept-language": fingerprint["accept_language"],
            "user-agent": fingerprint["user_agent"],
            "sec-ch-ua": fingerprint["sec_ch_ua"],
            "sec-ch-ua-mobile": fingerprint["sec_ch_ua_mobile"],
            "sec-ch-ua-platform": fingerprint["sec_ch_ua_platform"],
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-site",
            "referer": "https://blockstreet.money/"
        }
        
        response = session.get(
            "https://api.blockstreet.money/api/account/signnonce",
            headers=headers
        )
        
        data = response.json()
        if data.get('code') == 0:
            nonce = data.get('data', {}).get('signnonce')
            return nonce
        else:
            return None
            
    except Exception as e:
        return None

def register_account(session, address, private_key, nonce, invite_code, turnstile_token, fingerprint):
    """Register account with signature verification and unique fingerprint"""
    try:
        # Sign the nonce
        signature, issued_at, expiration_time, signed_address = sign_message_proper(private_key, nonce)
        
        # Prepare request body
        body = {
            "address": signed_address,
            "nonce": nonce,
            "signature": signature,
            "chainId": 10143,
            "issuedAt": issued_at,
            "expirationTime": expiration_time,
            "invite_code": invite_code
        }
        
        headers = {
            "accept": "application/json, text/plain, */*",
            "accept-language": fingerprint["accept_language"],
            "content-type": "application/json",
            "user-agent": fingerprint["user_agent"],
            "sec-ch-ua": fingerprint["sec_ch_ua"],
            "sec-ch-ua-mobile": fingerprint["sec_ch_ua_mobile"],
            "sec-ch-ua-platform": fingerprint["sec_ch_ua_platform"],
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-site",
            "origin": "https://blockstreet.money",
            "referer": "https://blockstreet.money/"
        }
        
        # Add Turnstile token
        if turnstile_token:
            headers["cf-turnstile-response"] = turnstile_token
        
        response = session.post(
            "https://api.blockstreet.money/api/account/signverify",
            headers=headers,
            json=body,
            timeout=30
        )
        
        data = response.json()
        
        if data.get('code') == 0 and data.get('data', {}).get('rst') == True:
            return True, "Registration successful"
        else:
            return False, f"{data.get('message', 'Unknown error')}"
            
    except Exception as e:
        return False, f"Exception: {str(e)}"

def save_wallet(address, private_key, filename="wallets.txt"):
    """Save wallet to file in format: address|privatekey"""
    try:
        with open(filename, 'a') as f:
            f.write(f"{address}|{private_key}\n")
        return True
    except Exception as e:
        return False

def human_delay(min_seconds=3, max_seconds=8):
    """Random delay to mimic human behavior"""
    delay = random.uniform(min_seconds, max_seconds)
    return delay

def main():
    print_banner()
    
    # Get user input
    invite_code = input(f"{Fore.CYAN}Referral Code: {Style.RESET_ALL}").strip()
    if not invite_code:
        log("error", "Referral code is required!")
        return
    
    try:
        num_accounts = int(input(f"{Fore.CYAN}Number of Accounts: {Style.RESET_ALL}"))
        if num_accounts <= 0:
            log("error", "Invalid number!")
            return
    except ValueError:
        log("error", "Please enter a valid number!")
        return
    
    # Get SCTG API key
    sctg_api_key = input(f"{Fore.CYAN}SCTG API Key: {Style.RESET_ALL}").strip()
    if not sctg_api_key:
        log("error", "API key is required!")
        return
    
    print()
    
    # Check balance
    balance = check_sctg_balance(sctg_api_key)
    if balance is not None and balance < 0.5:
        log("warning", f"Low balance: ${balance}")
    
    # Turnstile configuration
    site_key = "0x4AAAAAABpfyUqunlqwRBYN"
    page_url = "https://blockstreet.money/"
    
    print(f"\n{Fore.CYAN}{'─' * 60}{Style.RESET_ALL}")
    log("info", f"Starting registration for {num_accounts} account(s)")
    log("info", f"Anti-detection mode: ACTIVE")
    print(f"{Fore.CYAN}{'─' * 60}{Style.RESET_ALL}\n")
    
    success_count = 0
    failed_count = 0
    
    for i in range(num_accounts):
        print(f"\n{Fore.YELLOW}Account {i+1}/{num_accounts}{Style.RESET_ALL}")
        print(f"{Fore.LIGHTBLACK_EX}{'─' * 40}{Style.RESET_ALL}")
        
        # Generate unique browser fingerprint for this account
        fingerprint = generate_browser_fingerprint()
        log("info", f"Browser: {fingerprint['user_agent'][:50]}...")
        
        # Human-like delay before starting
        if i > 0:
            initial_delay = human_delay(2, 4)
            time.sleep(initial_delay)
        
        # Generate wallet
        address, private_key = generate_evm_wallet()
        log("info", f"Wallet: {address[:10]}...{address[-8:]}")
        
        # Create session with unique fingerprint
        session = requests.Session()
        
        # Human-like delay
        time.sleep(human_delay(1, 2))
        
        # Get nonce
        log("info", "Getting nonce...")
        nonce = get_sign_nonce(session, fingerprint)
        
        if not nonce:
            log("error", "Failed to get nonce")
            failed_count += 1
            continue
        
        log("success", f"Nonce: {nonce}")
        
        # Human-like delay
        time.sleep(human_delay(0.5, 1.5))
        
        # Solve Turnstile
        turnstile_token = solve_turnstile_with_sctg(
            sctg_api_key,
            site_key,
            page_url
        )
        
        if not turnstile_token:
            log("error", "Failed to solve captcha")
            failed_count += 1
            continue
        
        # Human-like delay before submitting
        time.sleep(human_delay(1, 2))
        
        # Register account (with retry on rate limit)
        log("info", "Registering...")
        success, message = register_account(
            session,
            address,
            private_key,
            nonce,
            invite_code,
            turnstile_token,
            fingerprint
        )
        
        if success:
            log("success", message)
            
            # Save wallet
            if save_wallet(address, private_key):
                log("success", "Wallet saved to wallets.txt")
                success_count += 1
            else:
                log("error", "Failed to save wallet")
                failed_count += 1
        else:
            log("error", message)
            failed_count += 1
        
        # Human-like delay between accounts
        if i < num_accounts - 1:
            delay = human_delay(20, 40)
            log("info", f"Waiting {delay:.1f}s before next account...")
            time.sleep(delay)
    
    # Summary
    print(f"\n{Fore.CYAN}{'═' * 60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}SUMMARY{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'═' * 60}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Successful: {success_count}{Style.RESET_ALL}")
    print(f"{Fore.RED}✗ Failed: {failed_count}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Total: {num_accounts}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'═' * 60}{Style.RESET_ALL}\n")
    
    # Check final balance
    if success_count > 0:
        check_sctg_balance(sctg_api_key)
    
    print()

if __name__ == "__main__":
    main()
