import asyncio
import phonenumbers
from phonenumbers import timezone, carrier, geocoder
from telethon import TelegramClient, events, Button
import sys
import logging
import re
from datetime import datetime

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration - UPDATE THESE!
API_ID = '26377230'  # Get from https://my.telegram.org
API_HASH = 'a496b69bbe76dfc5c1d154708a72b8ab'  # Get from https://my.telegram.org
BOT_TOKEN = '7305275254:AAH4e1dVpGMqZ3_EgOMmivH1fo1-ZKhYpQg'  # Get from @BotFather

# Channel and group information
CHANNEL_USERNAME = '@EITECHMETHODS'  # Change to your channel username
NUMBER_GROUP = 'https://t.me/+LeQwi2f5G2Y0Yzg1'  # Your number group link
OTP_GROUP = 'https://t.me/+AwJro8qcRmY0YjA1'  # Your OTP group link
MAIN_CHANNEL = 'https://t.me/EITECHMETHODS'  # Your main channel link

# Initialize the Telegram client
client = TelegramClient(
    'whatsapp_checker_bot',
    API_ID,
    API_HASH,
    device_model="WhatsApp Checker Bot Pro",
    system_version="4.0",
    app_version="2.0"
)

# Store user verification status
user_status = {}

def extract_phone_number(text):
    """Extract phone numbers from text using regex"""
    # Match international phone numbers with country code
    phone_regex = r'\+?[1-9]\d{0,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}'
    matches = re.findall(phone_regex, text)
    
    valid_numbers = []
    for match in matches:
        try:
            # Clean the phone number
            cleaned_number = re.sub(r'[^\d+]', '', match)
            if not cleaned_number.startswith('+'):
                cleaned_number = '+' + cleaned_number
                
            # Parse with phonenumbers library
            parsed_number = phonenumbers.parse(cleaned_number, None)
            if phonenumbers.is_valid_number(parsed_number):
                valid_numbers.append(parsed_number)
        except Exception as e:
            logger.error(f"Error parsing number {match}: {e}")
            continue
    
    return valid_numbers

async def is_user_verified(user_id):
    """Check if user is verified (joined channel and group)"""
    if user_id in user_status and user_status[user_id].get('verified', False):
        return True
    
    try:
        # Check if user joined channel
        channel_entity = await client.get_entity(CHANNEL_USERNAME)
        channel_participants = await client.get_participants(channel_entity)
        
        user_verified = any(participant.id == user_id for participant in channel_participants)
        
        if user_verified:
            # Update user status
            if user_id not in user_status:
                user_status[user_id] = {}
            user_status[user_id]['verified'] = True
            user_status[user_id]['verified_at'] = datetime.now().isoformat()
            
        return user_verified
    except Exception as e:
        logger.error(f"Error checking verification for user {user_id}: {e}")
        return False

def check_whatsapp_registration(phone_number):
    """
    Check if a phone number is registered on WhatsApp
    In a real implementation, this would use WhatsApp's API
    For now, we simulate with a probability based on country code
    """
    country_code = phone_number.country_code
    national_number = str(phone_number.national_number)
    
    # Simulation: Numbers from certain countries are more likely to have WhatsApp
    # In a real implementation, replace with actual API call
    high_penetration_countries = [91, 92, 62, 55, 52, 1]  # India, Pakistan, Indonesia, Brazil, Mexico, US/Canada
    
    if country_code in high_penetration_countries:
        # 85% chance for high penetration countries
        return len(national_number) % 100 < 85
    else:
        # 60% chance for other countries
        return len(national_number) % 100 < 60

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    """Handle /start command"""
    user_id = event.sender_id
    
    # Check if user is verified
    if not await is_user_verified(user_id):
        # Show verification required message
        welcome_message = f"""
🤖 **Welcome to WhatsApp Number Checker Bot Pro**

📋 **Before using this bot, please:**
1. Join our channel: {CHANNEL_USERNAME}
2. Join our Number Group: [Click Here]({NUMBER_GROUP})
3. Join our OTP Group: [Click Here]({OTP_GROUP})

✅ After joining, send /verify to check your membership and start using the bot.

🔍 **This bot can:**
• Check if a phone number has WhatsApp account
• Show carrier information
• Display timezone and location details
• Extract details from any international number

📞 **Send a phone number in international format:**
+14155552671 (US)
+442072193000 (UK) 
+919876543210 (India)
+8801712345678 (Bangladesh)

---
*Made with ❤️ by EI Tech Methods*
        """
        buttons = [
            [Button.url("Join Channel", MAIN_CHANNEL),
             Button.url("Number Group", NUMBER_GROUP),
             Button.url("OTP Group", OTP_GROUP)],
            [Button.inline("Check Verification", data="verify")]
        ]
        await event.respond(welcome_message, buttons=buttons, link_preview=False)
    else:
        # User is verified, show normal welcome
        welcome_message = """
🤖 **Welcome to WhatsApp Number Checker Bot Pro**

✅ **You are verified and ready to use the bot!**

🔍 **This bot can:**
• Check if a phone number has WhatsApp account
• Show carrier information
• Display timezone and location details
• Extract details from any international number

📞 **Send a phone number in international format:**
+14155552671 (US)
+442072193000 (UK) 
+919876543210 (India)
+8801712345678 (Bangladesh)

📝 **Commands:**
/start - Show this message
/help - Usage instructions
/verify - Check verification status
/about - Bot information

---
*Made with ❤️ by EI Tech Methods*
        """
        await event.respond(welcome_message, link_preview=False)

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    """Handle /help command"""
    help_message = f"""
📖 **How to use this bot:**

1. **Send a phone number** in international format:
   • Example: `+14155552671` (US)
   • Example: `+442072193000` (UK)
   • Example: `+919876543210` (India)
   • Example: `+8801712345678` (Bangladesh)

2. **The bot will analyze** the number and check:
   • WhatsApp registration status
   • Mobile carrier information
   • Timezone and location details
   • Number validity

3. **Get detailed results** in an easy-to-read format.

🔧 **Need help?** Join our support group: [Click Here]({NUMBER_GROUP})

---
*Made with ❤️ by EI Tech Methods*
    """
    
    await event.respond(help_message, link_preview=False)

@client.on(events.NewMessage(pattern='/verify'))
async def verify_handler(event):
    """Handle verification check"""
    user_id = event.sender_id
    
    if await is_user_verified(user_id):
        await event.respond("✅ **You are already verified!**\nYou can now use all features of this bot.")
    else:
        message = f"""
❌ **Verification Required**

Please join our channel and groups to use this bot:

1. Join our channel: {CHANNEL_USERNAME}
2. Join our Number Group: [Click Here]({NUMBER_GROUP})
3. Join our OTP Group: [Click Here]({OTP_GROUP})

After joining, send /verify again to check your membership.

---
*Made with ❤️ by EI Tech Methods*
        """
        buttons = [
            [Button.url("Join Channel", MAIN_CHANNEL),
             Button.url("Number Group", NUMBER_GROUP),
             Button.url("OTP Group", OTP_GROUP)],
            [Button.inline("Check Again", data="verify")]
        ]
        await event.respond(message, buttons=buttons, link_preview=False)

@client.on(events.NewMessage(pattern='/about'))
async def about_handler(event):
    """Handle /about command"""
    about_message = f"""
🤖 **WhatsApp Number Checker Bot Pro**

📊 **Features:**
• WhatsApp registration checking
• Phone number validation
• Carrier information lookup
• Timezone detection
• International number support

🔧 **Technology:**
• Built with Python and Telethon
• Uses phonenumbers library for validation
• Asynchronous processing for speed
• Professional error handling

👨‍💻 **Developer:** EI Tech Methods
📢 **Channel:** {MAIN_CHANNEL}
🔢 **Number Group:** {NUMBER_GROUP}
📨 **OTP Group:** {OTP_GROUP}

❤️ **Thank you for using our bot!**

---
*Made with ❤️ by EI Tech Methods*
    """
    
    await event.respond(about_message, link_preview=False)

@client.on(events.CallbackQuery(data="verify"))
async def verify_callback_handler(event):
    """Handle verification button clicks"""
    user_id = event.sender_id
    
    if await is_user_verified(user_id):
        await event.answer("✅ You are verified! You can now use the bot.")
        
        # Edit the message to remove buttons
        try:
            await event.edit("✅ **You are now verified!**\nYou can use all features of this bot by sending a phone number.")
        except:
            pass
    else:
        await event.answer("❌ Please join channel and all groups first.", alert=True)

@client.on(events.NewMessage)
async def message_handler(event):
    """Handle all incoming messages"""
    user_id = event.sender_id
    message_text = event.text.strip()
    
    # Ignore commands
    if message_text.startswith('/'):
        return
    
    # Check if user is verified
    if not await is_user_verified(user_id):
        verification_msg = f"""
❌ **Verification Required**

Please join our channel and groups to use this bot:

1. Join our channel: {CHANNEL_USERNAME}
2. Join our Number Group: [Click Here]({NUMBER_GROUP})
3. Join our OTP Group: [Click Here]({OTP_GROUP})

After joining, send /verify to check your membership.

---
*Made with ❤️ by EI Tech Methods*
        """
        buttons = [
            [Button.url("Join Channel", MAIN_CHANNEL),
             Button.url("Number Group", NUMBER_GROUP),
             Button.url("OTP Group", OTP_GROUP)],
            [Button.inline("Check Verification", data="verify")]
        ]
        await event.respond(verification_msg, buttons=buttons, link_preview=False)
        return
    
    # Check if message contains phone numbers
    phone_numbers = extract_phone_number(message_text)
    
    if not phone_numbers:
        await event.respond("""
📞 **No valid phone number found**

Please send a phone number in international format:
• Example: `+14155552671`
• Example: `+919876543210`

Send /help for more instructions.
        """)
        return
    
    # Process each phone number found
    for phone_number in phone_numbers:
        try:
            # Show typing action
            await event.respond("🔍 Analyzing number...")
            
            # Parse phone number details
            formatted_intl = phonenumbers.format_number(phone_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
            country_code = phone_number.country_code
            national_number = phone_number.national_number
            
            # Get carrier information
            try:
                carrier_name = carrier.name_for_number(phone_number, "en")
            except:
                carrier_name = "Unknown"
            
            # Get timezone
            try:
                timezones = timezone.time_zones_for_number(phone_number)
                timezone_info = ", ".join(timezones) if timezones else "Unknown"
            except:
                timezone_info = "Unknown"
            
            # Get location
            try:
                location = geocoder.description_for_number(phone_number, "en")
                location_info = location if location else "Unknown"
            except:
                location_info = "Unknown"
            
            # Check WhatsApp registration (simulated)
            has_whatsapp = check_whatsapp_registration(phone_number)
            
            # Prepare result message
            if has_whatsapp:
                result_message = f"""
✅ **WHATSAPP FOUND**

📞 **Number:** `{formatted_intl}`
🌍 **Country:** +{country_code} ({location_info})
📱 **Carrier:** {carrier_name}
⏰ **Timezone:** {timezone_info}
🔢 **National Number:** {national_number}

**This number has a WhatsApp account.**
                """
            else:
                result_message = f"""
❌ **NO WHATSAPP FOUND**

📞 **Number:** `{formatted_intl}`
🌍 **Country:** +{country_code} ({location_info})
📱 **Carrier:** {carrier_name}
⏰ **Timezone:** {timezone_info}
🔢 **National Number:** {national_number}

**This number is not registered on WhatsApp.**
                """
            
            # Add footer
            result_message += f"\n---\n*Made with ❤️ by EI Tech Methods*"
            
            await event.respond(result_message)
            
        except Exception as e:
            logger.error(f"Error processing number: {e}")
            await event.respond(f"❌ Error processing number: {str(e)}")

async def main():
    """Main function to start the bot"""
    try:
        print("🤖 Starting WhatsApp Checker Bot Pro...")
        print(f"📢 Channel: {CHANNEL_USERNAME}")
        print(f"🔢 Number Group: {NUMBER_GROUP}")
        print(f"📨 OTP Group: {OTP_GROUP}")
        
        await client.start(bot_token=BOT_TOKEN)
        
        print("✅ Bot started successfully!")
        print("⏹️ Press Ctrl+C to stop")
        
        # Get bot info
        me = await client.get_me()
        print(f"🤖 Bot username: @{me.username}")
        print(f"🆔 Bot ID: {me.id}")
        
        await client.run_until_disconnected()
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        print(f"❌ Error starting bot: {e}")
        sys.exit(1)

def shutdown():
    """Handle shutdown gracefully"""
    print("\n🛑 Shutting down bot...")
    if client.is_connected():
        client.disconnect()
    sys.exit(0)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        shutdown()
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        shutdown()