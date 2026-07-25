#!/usr/bin/env python3
# Telegram OSINT Bot - Free for All Users

import os
import json
import re
import time
import requests
import hashlib
from datetime import datetime
from typing import Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== CONFIGURATION ====================
BOT_TOKEN = '8923949686:AAFK-Hq15AJUgHSbPNQR6bPcrFK9BP-yxyI'
API_URL = f'https://api.telegram.org/bot{BOT_TOKEN}/'

# Admin IDs
ADMIN_IDS = [7173154160]  # আপনার ID

# API Endpoints
NUMBER_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=number&search={term}'
AADHAAR_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=aadhaar&search={term}'
FAMILY_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=family&search={term}'
PINCODE_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=pincode&search={term}'
IFSC_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=ifsc&search={term}'
TELEGRAM_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=telegram&search={term}'
INSTAGRAM_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=instagram&search={term}'
VEHICLE_API_ENDPOINT = 'https://nitin-apis-update-birthday-spacial.vercel.app/api?type=vehicle&search={term}'

STATE_DIR = './bot_states'
CACHE_DIR = './cache'
API_CONFIG_FILE = './api_config.json'
CHANNEL_CONFIG_FILE = './channel_config.json'

# Create directories
os.makedirs(STATE_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

# ==================== HELPER FUNCTIONS ====================
def http_get(url: str, use_cache: bool = False) -> str:
    """Make HTTP GET request with caching"""
    cache_key = hashlib.md5(url.encode()).hexdigest()
    cache_file = os.path.join(CACHE_DIR, f'{cache_key}.json')
    
    if use_cache and os.path.exists(cache_file):
        cache_age = time.time() - os.path.getmtime(cache_file)
        if cache_age < 300:
            with open(cache_file, 'r') as f:
                return f.read()
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code == 200:
            if use_cache:
                with open(cache_file, 'w') as f:
                    f.write(response.text)
            return response.text
        return f"Error: Request failed (HTTP {response.status_code})"
    except Exception as e:
        logger.error(f"HTTP request failed: {e}")
        return f"Error: {str(e)}"

def clean_response(response: str) -> str:
    """Remove unwanted footer text from API responses"""
    patterns = [
        r'💳 BUY API :.*?\n🆘 SUPPORT :.*?\n👮 Credit:.*?$',
        r'💳 BUY API :.*?\n🆘 SUPPORT :.*?$',
        r'BUY API:.*?\nSUPPORT:.*?$',
        r'Credit :.*?\nApi By :.*?$',
        r'👮 Credit:.*?$',
    ]
    for pattern in patterns:
        response = re.sub(pattern, '', response, flags=re.DOTALL)
    response = re.sub(r'\n{3,}', '\n\n', response)
    return response.strip()

def load_state(chat_id: str) -> Dict:
    """Load user state from file"""
    state_file = os.path.join(STATE_DIR, f'state_{chat_id}.json')
    if os.path.exists(state_file):
        try:
            with open(state_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_state(chat_id: str, state: Dict) -> None:
    """Save user state to file (functions removed)"""
    state_file = os.path.join(STATE_DIR, f'state_{chat_id}.json')
    state_to_save = {}
    for k, v in state.items():
        if not callable(v):
            state_to_save[k] = v
    with open(state_file, 'w') as f:
        json.dump(state_to_save, f, indent=2)

# ==================== API CONFIG FUNCTIONS ====================
def load_api_config() -> Dict:
    """API কনফিগ লোড করুন"""
    if os.path.exists(API_CONFIG_FILE):
        try:
            with open(API_CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_api_config(config: Dict) -> None:
    """API কনফিগ সেভ করুন"""
    with open(API_CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

# ==================== CHANNEL FUNCTIONS ====================
def load_channel_config() -> Dict:
    """Channel কনফিগ লোড করুন"""
    if os.path.exists(CHANNEL_CONFIG_FILE):
        try:
            with open(CHANNEL_CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {"channels": [], "force_join": False}

def save_channel_config(config: Dict) -> None:
    """Channel কনফিগ সেভ করুন"""
    with open(CHANNEL_CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

def check_user_in_channel(user_id: int, channel_username: str) -> bool:
    """চেক করুন ইউজার চ্যানেলে আছে কিনা"""
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getChatMember"
        params = {
            'chat_id': f'@{channel_username}',
            'user_id': user_id
        }
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                status = data.get('result', {}).get('status', '')
                return status in ['member', 'administrator', 'creator']
        return False
    except:
        return False

def get_channel_invite_link(channel_username: str) -> str:
    """চ্যানেলের ইনভাইট লিংক তৈরি করুন"""
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/createChatInviteLink"
        params = {
            'chat_id': f'@{channel_username}',
            'member_limit': 1
        }
        response = requests.post(url, data=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                return data.get('result', {}).get('invite_link', '')
        return f"https://t.me/{channel_username}"
    except:
        return f"https://t.me/{channel_username}"

def force_join_check(chat_id: str, user_id: int) -> bool:
    """ফোর্স জয়েন চেক করুন"""
    config = load_channel_config()
    
    if not config.get('force_join', False):
        return True
    
    channels = config.get('channels', [])
    if not channels:
        return True
    
    for channel in channels:
        if not check_user_in_channel(user_id, channel):
            invite_link = get_channel_invite_link(channel)
            send_message(
                chat_id,
                f"⚠️ <b>Join Channel Required!</b>\n\n"
                f"You must join the channel to use this bot.\n\n"
                f"📢 <b>Channel:</b> @{channel}\n"
                f"🔗 <b>Link:</b> {invite_link}\n\n"
                f"After joining, press /start again."
            )
            return False
    
    return True

def is_admin(chat_id: int) -> bool:
    """চেক করুন ইউজার অ্যাডমিন কিনা"""
    return chat_id in ADMIN_IDS

def get_users_count() -> int:
    """ইউজার কাউন্ট বের করুন"""
    try:
        files = os.listdir(STATE_DIR)
        return len([f for f in files if f.startswith('state_')])
    except:
        return 0

def broadcast_message(chat_id: str, message: str) -> None:
    """সব ইউজারকে মেসেজ পাঠান"""
    try:
        for file in os.listdir(STATE_DIR):
            if file.startswith('state_'):
                user_id = file.replace('state_', '').replace('.json', '')
                try:
                    send_message(user_id, message)
                    time.sleep(0.5)
                except:
                    pass
    except:
        pass

# ==================== TELEGRAM API FUNCTIONS ====================
def send_message(chat_id: str, text: str, reply_markup: Dict = None) -> Optional[Dict]:
    """Send text message"""
    payload = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': 'HTML'
    }
    if reply_markup:
        payload['reply_markup'] = json.dumps(reply_markup)
    
    try:
        response = requests.post(API_URL + 'sendMessage', data=payload, timeout=10)
        return response.json()
    except Exception as e:
        logger.error(f"Failed to send message: {e}")
        return None

def send_photo(chat_id: str, photo_url: str, caption: str = '', reply_markup: Dict = None) -> Optional[Dict]:
    """Send photo message"""
    payload = {
        'chat_id': chat_id,
        'photo': photo_url,
        'caption': caption,
        'parse_mode': 'HTML'
    }
    if reply_markup:
        payload['reply_markup'] = json.dumps(reply_markup)
    
    try:
        response = requests.post(API_URL + 'sendPhoto', data=payload, timeout=10)
        return response.json()
    except Exception as e:
        logger.error(f"Failed to send photo: {e}")
        return None

# ==================== KEYBOARDS ====================
def get_main_keyboard() -> Dict:
    """Main keyboard layout for all users"""
    return {
        'keyboard': [
            [{'text': '📱 NUMBER LOOKUP'}, {'text': '🪪 AADHAAR LOOKUP'}],
            [{'text': '👨‍👩‍👧‍👦 FAMILY LOOKUP'}, {'text': '📍 PINCODE LOOKUP'}],
            [{'text': '🏦 IFSC LOOKUP'}, {'text': '📸 INSTAGRAM LOOKUP'}],
            [{'text': '📞 TELEGRAM LOOKUP'}, {'text': '🚗 VEHICLE LOOKUP'}]
        ],
        'resize_keyboard': True
    }

def get_cancel_keyboard() -> Dict:
    """Cancel keyboard"""
    return {
        'keyboard': [[{'text': '↩️ CANCEL'}]],
        'resize_keyboard': True
    }

def get_admin_keyboard() -> Dict:
    """Admin Panel Keyboard"""
    return {
        'keyboard': [
            [{'text': '📊 Users Count'}, {'text': '📋 Admin List'}],
            [{'text': '🔧 API Manager'}, {'text': '🌐 API URL Manager'}],
            [{'text': '📢 Broadcast'}, {'text': '📁 DB Backup'}],
            [{'text': '📨 Channel Manager'}, {'text': '🔙 Back to Menu'}]
        ],
        'resize_keyboard': True
    }

def get_api_manager_keyboard() -> Dict:
    """API Manager Keyboard"""
    return {
        'keyboard': [
            [{'text': '📊 View Current APIs'}, {'text': '🔙 Back to Admin'}]
        ],
        'resize_keyboard': True
    }

def get_channel_keyboard() -> Dict:
    """Channel Manager Keyboard"""
    config = load_channel_config()
    channels = config.get('channels', [])
    force_join = config.get('force_join', False)
    
    keyboard = []
    
    status = "✅ ON" if force_join else "❌ OFF"
    keyboard.append([{'text': f'🔒 Force Join: {status}'}])
    
    if channels:
        for channel in channels:
            keyboard.append([{'text': f'📢 {channel}'}])
    
    keyboard.append([{'text': '➕ Add Channel'}, {'text': '➖ Remove Channel'}])
    keyboard.append([{'text': '🔙 Back to Admin'}])
    
    return {
        'keyboard': keyboard,
        'resize_keyboard': True
    }

# ==================== FORMAT FUNCTIONS ====================
def format_number_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response:
        if retry:
            time.sleep(1)
            url = NUMBER_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_number_response(retry_response, term, False)
        return "❌ Error: No data found for this number."
    
    response = clean_response(response)
    return f"🔍 <b>NUMBER LOOKUP RESULT</b>\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def format_aadhaar_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response:
        if retry:
            time.sleep(1)
            url = AADHAAR_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_aadhaar_response(retry_response, term, False)
        return "❌ Error: No data found for this Aadhaar number."
    
    response = clean_response(response)
    return f"🪪 <b>AADHAAR LOOKUP RESULT</b>\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def format_pincode_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response:
        if retry:
            time.sleep(1)
            url = PINCODE_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_pincode_response(retry_response, term, False)
        return "❌ Error: No data found for this pincode."
    
    response = clean_response(response)
    return f"📍 <b>PINCODE LOOKUP RESULT</b>\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def format_family_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response or len(response) < 20:
        if retry:
            time.sleep(1)
            url = FAMILY_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_family_response(retry_response, term, False)
        return f"❌ No family records found for: {term}"
    
    if "<!DOCTYPE" in response or "<html" in response:
        return "❌ API temporarily unavailable. Please try again later."
    
    response = clean_response(response)
    
    if len(response) < 15:
        return "❌ No family data found for this Aadhaar number."
    
    return f"👨‍👩‍👧‍👦 <b>FAMILY LOOKUP RESULT</b>\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def format_ifsc_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response:
        if retry:
            time.sleep(1)
            url = IFSC_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_ifsc_response(retry_response, term, False)
        return f"❌ Error: No IFSC data found for: {term}"
    
    response = clean_response(response)
    return f"🏦 <b>IFSC LOOKUP RESULT</b>\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def format_telegram_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response or len(response) < 30:
        if retry:
            time.sleep(1)
            url = TELEGRAM_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_telegram_response(retry_response, term, False)
        return "❌ Error: No data found for this Telegram ID/Username."
    
    response = clean_response(response)
    return f"{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def format_instagram_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response or len(response) < 30:
        if retry:
            time.sleep(1)
            url = INSTAGRAM_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_instagram_response(retry_response, term, False)
        return "❌ Error: No data found for this Instagram username."
    
    try:
        data = json.loads(response)
        if data.get('status') and data.get('data', {}).get('profile'):
            profile = data['data']['profile']
            output = f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n📸 <b>INSTAGRAM LOOKUP RESULT</b>\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            output += f"Lookup Result for: @{profile.get('username', term)}\n"
            output += f"────────────────────────\n\n"
            output += f"🆔 ID: {profile.get('id', 'N/A')}\n"
            output += f"👤 Username: @{profile.get('username', 'N/A')}\n"
            output += f"📛 Full Name: {profile.get('full_name', 'N/A')}\n"
            output += f"📝 Bio: {profile.get('biography', 'N/A')}\n"
            output += f"🔒 Private: {'Yes' if profile.get('is_private') else 'No'}\n"
            output += f"✅ Verified: {'Yes' if profile.get('is_verified') else 'No'}\n"
            output += f"👥 Followers: {profile.get('followers', 0):,}\n"
            output += f"👣 Following: {profile.get('following', 0):,}\n"
            output += f"📸 Posts: {profile.get('posts', 0)}\n"
            output += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            return output
    except:
        pass
    
    response = clean_response(response)
    return f"📸 <b>INSTAGRAM LOOKUP RESULT</b>\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def format_vehicle_response(response: str, term: str, retry: bool = True) -> str:
    if "Error" in response or not response or len(response) < 20:
        if retry:
            time.sleep(1)
            url = VEHICLE_API_ENDPOINT.replace('{term}', term)
            retry_response = http_get(url)
            return format_vehicle_response(retry_response, term, False)
        return "❌ Error: No data found for this vehicle number."
    
    response = clean_response(response)
    return f"🚗 <b>VEHICLE LOOKUP RESULT</b>\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{response}\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# ==================== ADMIN FUNCTIONS ====================
def handle_admin(chat_id: str, text: str) -> bool:
    """Admin কমান্ড হ্যান্ডেল করুন"""
    if not is_admin(int(chat_id)):
        return False
    
    state = load_state(chat_id)
    config = load_channel_config()
    
    # ===== CHANNEL MANAGER =====
    if text == '📨 Channel Manager':
        send_message(chat_id, "📨 <b>Channel Manager</b>\n\nManage force join channels:", get_channel_keyboard())
        return True
    
    elif text == '🔒 Force Join: ✅ ON' or text == '🔒 Force Join: ❌ OFF':
        config['force_join'] = not config.get('force_join', False)
        save_channel_config(config)
        status = "ON" if config['force_join'] else "OFF"
        send_message(chat_id, f"✅ Force Join is now <b>{status}</b>", get_channel_keyboard())
        return True
    
    elif text.startswith('📢 '):
        channel_name = text.replace('📢 ', '')
        if channel_name in config.get('channels', []):
            config['channels'].remove(channel_name)
            save_channel_config(config)
            send_message(chat_id, f"✅ Removed channel: @{channel_name}", get_channel_keyboard())
        return True
    
    elif text == '➕ Add Channel':
        state['stage'] = 'awaiting_channel_add'
        save_state(chat_id, state)
        send_message(
            chat_id,
            "➕ <b>Add Channel</b>\n\n"
            "Send the channel username (without @):\n\n"
            "Example: <code>my_channel</code>\n\n"
            "⚠️ Make sure the bot is admin in the channel.",
            get_cancel_keyboard()
        )
        return True
    
    elif text == '➖ Remove Channel':
        channels = config.get('channels', [])
        if not channels:
            send_message(chat_id, "❌ No channels to remove.", get_channel_keyboard())
            return True
        
        channel_list = "\n".join([f"📢 @{ch}" for ch in channels])
        send_message(
            chat_id,
            f"➖ <b>Remove Channel</b>\n\n"
            f"Click on a channel from the keyboard to remove it.\n\n"
            f"Current channels:\n{channel_list}",
            get_channel_keyboard()
        )
        return True
    
    if state.get('stage') == 'awaiting_channel_add':
        channel = text.strip().replace('@', '')
        if channel:
            try:
                url = f"https://api.telegram.org/bot{BOT_TOKEN}/getChat"
                params = {'chat_id': f'@{channel}'}
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('ok'):
                        if channel not in config.get('channels', []):
                            config.setdefault('channels', []).append(channel)
                            save_channel_config(config)
                            send_message(
                                chat_id,
                                f"✅ Channel added: @{channel}\n\n"
                                f"🔗 Invite Link: https://t.me/{channel}",
                                get_channel_keyboard()
                            )
                        else:
                            send_message(chat_id, f"⚠️ Channel @{channel} already exists.", get_channel_keyboard())
                    else:
                        send_message(chat_id, f"❌ Channel @{channel} not found.", get_cancel_keyboard())
                else:
                    send_message(chat_id, f"❌ Failed to verify channel.", get_cancel_keyboard())
            except Exception as e:
                send_message(chat_id, f"❌ Error: {str(e)}", get_cancel_keyboard())
            
            state['stage'] = 'idle'
            save_state(chat_id, state)
        return True
    
    elif text == '🔙 Back to Admin':
        send_message(chat_id, "🔙 Back to admin panel.", get_admin_keyboard())
        return True
    
    # ===== OTHER ADMIN COMMANDS =====
    if text == '📊 Users Count':
        count = get_users_count()
        send_message(chat_id, f"📊 <b>Total Users:</b> {count}", get_admin_keyboard())
        return True
    
    elif text == '📋 Admin List':
        admins = "\n".join([f"👤 {admin}" for admin in ADMIN_IDS])
        send_message(chat_id, f"📋 <b>Admin List:</b>\n\n{admins}", get_admin_keyboard())
        return True
    
    elif text == '🔧 API Manager':
        config = load_api_config()
        if config:
            urls = "\n".join([f"📌 {k}: {v[:50]}..." for k, v in config.items()])
            send_message(chat_id, f"🔧 <b>Current Custom APIs:</b>\n\n{urls}", get_api_manager_keyboard())
        else:
            send_message(chat_id, "🔧 <b>No custom APIs set.</b>\n\nUsing default APIs.", get_api_manager_keyboard())
        return True
    
    elif text == '🌐 API URL Manager':
        config = load_api_config()
        if config:
            urls = "\n".join([f"📌 {k}: {v[:50]}..." for k, v in config.items()])
            send_message(chat_id, f"🌐 <b>Current Custom APIs:</b>\n\n{urls}", get_admin_keyboard())
        else:
            send_message(chat_id, "🌐 <b>No custom APIs set.</b>", get_admin_keyboard())
        return True
    
    elif text == '📢 Broadcast':
        state['stage'] = 'awaiting_broadcast'
        save_state(chat_id, state)
        send_message(chat_id, "📢 <b>Broadcast Message</b>\n\nSend the message:", get_cancel_keyboard())
        return True
    
    elif text == '📁 DB Backup':
        backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        os.system(f"zip -r {backup_file} {STATE_DIR} {CACHE_DIR}")
        send_message(chat_id, f"✅ Backup created: {backup_file}", get_admin_keyboard())
        return True
    
    elif text == '🔙 Back to Menu':
        send_message(chat_id, "🔙 Back to main menu.", get_main_keyboard())
        return True
    
    # Handle broadcast input
    if state.get('stage') == 'awaiting_broadcast':
        broadcast_message(chat_id, text)
        send_message(chat_id, "✅ Broadcast sent to all users!", get_admin_keyboard())
        state['stage'] = 'idle'
        save_state(chat_id, state)
        return True
    
    return False

# ==================== MAIN BOT LOGIC ====================
def handle_message(update: Dict) -> None:
    """Handle incoming messages"""
    message = update.get('message')
    
    if not message:
        return
    
    chat_id = str(message['chat']['id'])
    user_id = message['from']['id']
    text = message.get('text', '').strip()
    
    if not text:
        return
    
    # Force Join Check
    if not force_join_check(chat_id, user_id):
        return
    
    # Admin Check
    if is_admin(int(chat_id)):
        if handle_admin(chat_id, text):
            return
    
    # Load user state
    state = load_state(chat_id)
    
    # Handle /start command
    if text == '/start':
        welcome_caption = """╔══════════════════════════════════╗
║ 🔥 𝐖ᴇʟᴄᴏᴍᴇ 𝐓ᴏ — 𝐎𝐬𝐢𝐧𝐭 𝐈𝐧𝐟𝐨𝐫𝐦𝐚𝐭𝐢𝐨𝐧 🔥 ║
╠══════════════════════════════════╣
║                                    ║
║ 💎 Free 𝐁ᴏᴛ 𝐀ɴᴅ 𝐔ɴʟɪᴍɪᴛᴇᴅ            ║
║                                    ║
╚══════════════════════════════════╝"""
        
        send_photo(chat_id, 'https://i.postimg.cc/JnshNsjZ/IM-2557.jpg', welcome_caption, get_main_keyboard())
        state['stage'] = 'idle'
        save_state(chat_id, state)
        return
    
    # Handle cancel button
    if text == '↩️ CANCEL':
        send_message(chat_id, "❌ Cancelled.", get_main_keyboard())
        state['stage'] = 'idle'
        save_state(chat_id, state)
        return
    
    # Lookup configurations
    lookups = {
        '📱 NUMBER LOOKUP': {
            'stage': 'awaiting_number',
            'prompt': "📱 <b>Number Lookup</b>\n\nSend 10 digit mobile number:\n\nExample: <code>1234567890</code>",
            'api_endpoint': NUMBER_API_ENDPOINT,
            'format_func': format_number_response,
            'pattern': r'^\d{10}$',
            'error_msg': "❌ Invalid mobile number! Send 10 digits only."
        },
        '🪪 AADHAAR LOOKUP': {
            'stage': 'awaiting_aadhaar',
            'prompt': "🪪 <b>Aadhaar Lookup</b>\n\nSend 12 digit Aadhaar number:\n\nExample: <code>123456789012</code>",
            'api_endpoint': AADHAAR_API_ENDPOINT,
            'format_func': format_aadhaar_response,
            'pattern': r'^\d{12}$',
            'error_msg': "❌ Invalid Aadhaar number! Send 12 digits only."
        },
        '👨‍👩‍👧‍👦 FAMILY LOOKUP': {
            'stage': 'awaiting_family',
            'prompt': "👨‍👩‍👧‍👦 <b>Family Lookup</b>\n\nSend Aadhaar Number:\n\nExample: <code>123456789012</code>",
            'api_endpoint': FAMILY_API_ENDPOINT,
            'format_func': format_family_response,
            'pattern': r'^\d{12}$',
            'error_msg': "❌ Invalid Aadhaar number! Send 12 digit number."
        },
        '📍 PINCODE LOOKUP': {
            'stage': 'awaiting_pincode',
            'prompt': "📍 <b>Pincode Lookup</b>\n\nSend 6 digit PINCODE:\n\nExample: <code>123456</code>",
            'api_endpoint': PINCODE_API_ENDPOINT,
            'format_func': format_pincode_response,
            'pattern': r'^\d{6}$',
            'error_msg': "❌ Invalid pincode! Send 6 digits only."
        },
        '🏦 IFSC LOOKUP': {
            'stage': 'awaiting_ifsc',
            'prompt': "🏦 <b>IFSC Lookup</b>\n\nSend IFSC Code:\n\nExample: <code>SBIN0001234</code>",
            'api_endpoint': IFSC_API_ENDPOINT,
            'format_func': format_ifsc_response,
            'pattern': r'^[A-Z]{4}0[A-Z0-9]{6}$',
            'clean': 'upper',
            'error_msg': "❌ Invalid IFSC code! Format: 4 letters + 0 + 6 digits/letters"
        },
        '📸 INSTAGRAM LOOKUP': {
            'stage': 'awaiting_instagram',
            'prompt': "📸 <b>Instagram Lookup</b>\n\nSend Instagram username:\n\nExample: <code>instagramuser</code>",
            'api_endpoint': INSTAGRAM_API_ENDPOINT,
            'format_func': format_instagram_response,
            'pattern': r'^[a-zA-Z0-9_.]{1,30}$',
            'error_msg': "❌ Invalid Instagram username! Use letters, numbers, underscore, dot."
        },
        '📞 TELEGRAM LOOKUP': {
            'stage': 'awaiting_telegram',
            'prompt': "📞 <b>Telegram Lookup</b>\n\nSend Telegram User ID or Username:\n\nExample: <code>1234567890</code> or <code>@username</code>",
            'api_endpoint': TELEGRAM_API_ENDPOINT,
            'format_func': format_telegram_response,
            'pattern': r'^(@?[a-zA-Z0-9_]{5,32}|\d+)$',
            'error_msg': "❌ Invalid Telegram ID/Username!"
        },
        '🚗 VEHICLE LOOKUP': {
            'stage': 'awaiting_vehicle',
            'prompt': "🚗 <b>Vehicle Lookup</b>\n\nSend vehicle registration number:\n\nExample: <code>AB01PB6268</code>",
            'api_endpoint': VEHICLE_API_ENDPOINT,
            'format_func': format_vehicle_response,
            'pattern': r'^[A-Z]{2}[0-9]{1,2}[A-Z]{1,2}[0-9]{4}$',
            'clean': 'upper',
            'error_msg': "❌ Invalid vehicle number!\n\nValid formats:\n├─ BR07PB6268\n├─ UP32AB1234\n├─ DL09C1234\n└─ MH12AB1234"
        }
    }
    
    # Check if message is a lookup button
    if text in lookups:
        cfg = lookups[text]
        send_message(chat_id, cfg['prompt'], get_cancel_keyboard())
        state['stage'] = cfg['stage']
        state['api_endpoint'] = cfg['api_endpoint']
        state['current_lookup'] = text
        if 'pattern' in cfg:
            state['pattern'] = cfg['pattern']
        if 'clean' in cfg:
            state['clean'] = cfg['clean']
        if 'error_msg' in cfg:
            state['error_msg'] = cfg['error_msg']
        save_state(chat_id, state)
        return
    
    # Handle input for lookups
    if state.get('stage') in ['awaiting_number', 'awaiting_aadhaar', 'awaiting_family', 'awaiting_pincode', 'awaiting_ifsc', 'awaiting_instagram', 'awaiting_telegram', 'awaiting_vehicle']:
        query = text
        
        if state.get('clean') == 'upper':
            query = query.upper()
        
        if 'pattern' in state:
            if not re.match(state['pattern'], query):
                error_msg = state.get('error_msg', "❌ Invalid input format! Please try again.")
                send_message(chat_id, error_msg, get_cancel_keyboard())
                return
        
        if query:
            send_message(chat_id, "⏳ Fetching details...")
            url = state['api_endpoint'].replace('{term}', query)
            response = http_get(url)
            
            lookup_name = state.get('current_lookup')
            if lookup_name and lookup_name in lookups:
                format_func = lookups[lookup_name]['format_func']
                formatted = format_func(response, query)
                send_message(chat_id, formatted, get_main_keyboard())
            else:
                send_message(chat_id, "❌ Error: Lookup not found.", get_main_keyboard())
            
            state['stage'] = 'idle'
            save_state(chat_id, state)
        else:
            send_message(chat_id, "❌ Invalid input! Please try again.", get_cancel_keyboard())
        return
    
    # Unknown command
    if text and not text.startswith('/'):
        send_message(chat_id, "❌ Unknown command. Use buttons.", get_main_keyboard())

def main():
    """Main bot loop"""
    logger.info("Bot started. Polling for updates...")
    
    last_update_id = 0
    
    while True:
        try:
            response = requests.get(
                API_URL + 'getUpdates',
                params={'offset': last_update_id + 1, 'timeout': 30},
                timeout=35
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    for update in data.get('result', []):
                        last_update_id = update['update_id']
                        handle_message(update)
            
            time.sleep(1)
            
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
            break
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
            time.sleep(5)

if __name__ == '__main__':
    main()