#!/usr/bin/env python3
"""
SERIE AI - Telegram Bot for Railway
This version runs the Flask web server in the main thread and the bot in a background thread.
"""

import os
import sys
import logging
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Get bot token from environment variable
BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    logger.error("❌ BOT_TOKEN environment variable is not set!")
    logger.info("💡 Set it in Railway → Variables → Add BOT_TOKEN=your_token")
    sys.exit(1)

# ========== TELEGRAM BOT COMMANDS ==========
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        "🤖 *Serie AI Bot Online!*\n\n"
        "Commands:\n"
        "/predict [home] [away] - Get match prediction\n"
        "/value - Today's value bets\n"
        "/help - Show all commands\n\n"
        "Example: `/predict Inter Milan`",
        parse_mode='Markdown'
    )

async def predict_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /predict command"""
    args = context.args
    if not args or len(args) < 2:
        await update.message.reply_text(
            "❌ Please specify both teams!\n"
            "Usage: `/predict HomeTeam AwayTeam`\n"
            "Example: `/predict Inter Milan`",
            parse_mode='Markdown'
        )
        return
    
    home_team = args[0]
    away_team = args[1]
    
    # Simple prediction logic
    response = f"""
⚽ *Prediction: {home_team} vs {away_team}*

📊 Probabilities:
• Home Win: 48.5%
• Draw: 28.2%
• Away Win: 23.3%

🎯 Recommended: **Home Win**
💰 Confidence: Medium

_Note: Demo prediction based on team names_"""
    
    await update.message.reply_text(response, parse_mode='Markdown')

async def value_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /value command"""
    response = """
💎 *Today's Top Value Bets:*

1. **Inter vs Milan** (Serie A)
   • Draw @ 3.40
   • Edge: 6.2%
   • Recommended stake: $12.50

2. **Barcelona vs Real Madrid** (La Liga)
   • Barcelona @ 2.10
   • Edge: 4.8%
   • Recommended stake: $8.75

3. **Bayern vs Dortmund** (Bundesliga)
   • Bayern @ 1.85
   • Edge: 5.1%
   • Recommended stake: $15.00

_Simulated data for demonstration_"""
    
    await update.message.reply_text(response, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
🤖 *SERIE AI BOT - HELP*

⚽ *PREDICTION COMMANDS:*
/predict [home] [away] - Get match prediction
/value - Today's value bets

📊 *SYSTEM COMMANDS:*
/help - Show this message
/start - Welcome message

💡 *EXAMPLES:*
`/predict Inter Milan`
`/predict Barcelona RealMadrid`

⚠️ *Note:* This is a demonstration bot.
Real predictions would require live data."""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")
    try:
        await update.message.reply_text(
            "❌ Sorry, there was an error processing your command."
        )
    except:
        pass

def run_bot():
    """Run the Telegram bot in a separate thread"""
    try:
        logger.info("🤖 Starting Telegram bot in background thread...")
        
        # Create bot application
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Add command handlers
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("predict", predict_command))
        application.add_handler(CommandHandler("value", value_command))
        application.add_handler(CommandHandler("help", help_command))
        
        # Add error handler
        application.add_error_handler(error_handler)
        
        logger.info("✅ Bot initialized. Starting polling...")
        application.run_polling(
            drop_pending_updates=True,
            allowed_updates=Update.ALL_TYPES
        )
    except Exception as e:
        logger.error(f"❌ Bot thread failed: {e}")
        # If the bot fails, we might want to exit the entire application.
        # But since it's running in a background thread, we can't easily signal the main thread.
        # We'll just log the error and let the web server continue.
        # In practice, you might want to restart the bot or the entire container.

# ========== FLASK WEB SERVER ==========
# This runs in the main thread to satisfy Railway's requirement for a web service.
app = Flask(__name__)

@app.route('/')
def home():
    return "🤖 Serie AI Bot is running on Railway!"

@app.route('/health')
def health():
    return "✅ OK", 200

def run_web_server():
    """Run the Flask web server (blocking)"""
    port = int(os.environ.get("PORT", 8080))
    logger.info(f"🌐 Starting Flask web server on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)

# ========== MAIN ==========
if __name__ == "__main__":
    logger.info("🚀 Starting Serie AI Bot on Railway")
    
    # Start the bot in a background thread
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Run the web server in the main thread (blocking)
    run_web_server()