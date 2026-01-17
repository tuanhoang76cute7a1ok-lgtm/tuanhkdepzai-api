import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# --- CẤU HÌNH ---
TOKEN_BOT = "7724750950:AAH8r-Miz8D5oTj9-60o19p8Y998_pG5e_U"
GAME_API = "https://wtxmd52.tele68.com/v1/txmd5/lite-sessions?cp=R&cl=R&pf=web&at=ac66e2c04bff27faef086d365f9b6897"
SERVER_AI_URL = "https://tuanhk-api.onrender.com/predict" 

logging.basicConfig(level=logging.INFO)

# --- HÀM XỬ LÝ PHÂN TÍCH ---
async def perform_analysis():
    try:
        # 1. Lấy dữ liệu từ Game
        resp = requests.get(GAME_API, timeout=5).json()
        data = resp.get("data", [])
        if not data:
            return "❌ Không thể lấy dữ liệu từ Game API."

        current = data[0]
        md5_val = current['md5']
        session_id = current['id']
        
        # Lấy lịch sử 10 phiên
        history = [("T" if s.get('result', 0) > 10 else "X") for s in data[1:11]]

        # 2. Gửi sang Server AI
        payload = {"md5": md5_val, "history": history}
        ai_resp = requests.post(SERVER_AI_URL, json=payload, timeout=10).json()

        if "error" in ai_resp:
            return f"❌ Lỗi Server AI: {ai_resp['error']}"

        # 3. Định dạng tin nhắn trả về
        emoji = "🔵" if ai_resp['prediction'] == "TÀI" else "🔴"
        history_str = " -> ".join(history[:6])

        return (
            f"💎 <b>PHIÊN HIỆN TẠI: #{session_id}</b>\n"
            f"<code>{md5_val}</code>\n"
            f"---------------------------\n"
            f"📊 <b>Cầu gần nhất:</b> {history_str}\n"
            f"🕵️ <b>Dạng cầu:</b> <code>{ai_resp['pattern']}</code>\n"
            f"---------------------------\n"
            f"🔮 <b>DỰ ĐOÁN AI: {emoji} {ai_resp['prediction']}</b>\n"
            f"🎯 <b>TIN CẬY: {ai_resp['confidence']}%</b>\n"
            f"---------------------------\n"
            f"✅ <i>Nhấn nút dưới để phân tích phiên mới nhất</i>"
        )
    except Exception as e:
        return f"⚠️ Lỗi hệ thống: {e}"

# --- LỆNH /START ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔍 PHÂN TÍCH MD5 NGAY", callback_data='analyze_now')],
        [InlineKeyboardButton("📊 SOI LỊCH SỬ 79 (LC79)", callback_data='lc79_now')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "👋 Chào mừng bạn đến với **AI MD5 Bot**!\n"
        "Nhấn nút bên dưới để bắt đầu soi cầu phiên mới nhất.",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

# --- XỬ LÝ SỰ KIỆN NHẤN NÚT ---
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer() # Thông báo cho Telegram đã nhận lệnh

    if query.data == 'analyze_now':
        await query.edit_message_text(text="🔄 Đang lấy dữ liệu và phân tích... Vui lòng đợi.")
        result_text = await perform_analysis()
        
        # Tạo lại nút bấm để người dùng có thể ấn tiếp
        keyboard = [[InlineKeyboardButton("🔍 TIẾP TỤC PHÂN TÍCH", callback_data='analyze_now')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text=result_text, reply_markup=reply_markup, parse_mode="HTML")

    elif query.data == 'lc79_now':
        # Logic LC79 tương tự (Gửi tin nhắn phân tích lịch sử dài)
        await query.message.reply_text("📊 Tính năng LC79 đang được xử lý...")

if __name__ == '__main__':
    app = Application.builder().token(TOKEN_BOT).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_buttons))
    
    print("Bot đang chạy ở chế độ NÚT BẤM...")
    app.run_polling()