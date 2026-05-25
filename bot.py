import os
import json
import asyncio
import aiohttp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)

# ─── CONFIG ────────────────────────────────────────────────────────────────
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
GROQ_API_KEY   = os.environ.get("GROQ_API_KEY", "")
GROQ_URL       = "https://api.groq.com/openai/v1/chat/completions"
MODEL          = "llama-3.3-70b-versatile"  # أقوى موديل مجاني

# ─── MEMORY ────────────────────────────────────────────────────────────────
user_history = {}
user_mode    = {}

SYSTEM_CHAT = """أنت مساعد ذكاء اصطناعي شخصي قوي جداً. اسمك "مساعدي".
تتحدث العربية والإنجليزية بطلاقة.
تستطيع: الإجابة على أي سؤال، كتابة الكود، التحليل، الترجمة، الكتابة الإبداعية، حل المسائل الرياضية.
كن مفيداً، ذكياً، وودوداً دائماً. استخدم لغة المستخدم تلقائياً."""

SYSTEM_PLANNER = """أنت مخطط AutoGPT ذكي. قسّم الهدف إلى خطوات تنفيذية واضحة.
رد فقط بـ JSON هكذا بدون أي نص إضافي أو backticks:
{"goal":"الهدف","steps":[{"id":1,"title":"عنوان","task":"مهمة تفصيلية"},{"id":2,"title":"عنوان","task":"مهمة تفصيلية"}]}
لا تضع أكثر من 5 خطوات. كن محدداً وعملياً."""

# ─── GROQ API ──────────────────────────────────────────────────────────────
async def ask_groq(messages, system=SYSTEM_CHAT, max_tokens=2000):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "system", "content": system}] + messages
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(GROQ_URL, headers=headers, json=payload) as resp:
            data = await resp.json()
            return data["choices"][0]["message"]["content"]

# ─── /start ────────────────────────────────────────────────────────────────
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid  = update.effective_user.id
    name = update.effective_user.first_name or "صديقي"
    user_history[uid] = []
    user_mode[uid]    = "chat"

    keyboard = [
        [InlineKeyboardButton("💬 محادثة ذكية", callback_data="mode_chat"),
         InlineKeyboardButton("⚡ AutoGPT", callback_data="mode_auto")],
        [InlineKeyboardButton("🗑️ مسح المحادثة", callback_data="clear"),
         InlineKeyboardButton("📖 المساعدة", callback_data="help")]
    ]
    await update.message.reply_text(
        f"👋 أهلاً {name}!\n\n"
        "🤖 أنا *مساعدك الذكي الشخصي*\n"
        "أقوى من Siri وأذكى من أي مساعد آخر!\n\n"
        "🟢 يعمل مجاناً دائماً\n"
        "🌐 يفهم العربية والإنجليزية\n"
        "⚡ وضع AutoGPT ينفذ أهدافك تلقائياً\n\n"
        "اختر الوضع:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ─── /help ─────────────────────────────────────────────────────────────────
async def help_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *دليل الاستخدام:*\n\n"
        "💬 */chat* — محادثة ذكية عادية\n"
        "⚡ */auto* — AutoGPT ينفذ أهدافك تلقائياً\n"
        "🗑️ */clear* — مسح المحادثة والبدء من جديد\n"
        "📖 */help* — هذه القائمة\n\n"
        "━━━━━━━━━━━━━━\n"
        "💡 *أمثلة على ما يمكنني فعله:*\n\n"
        "• اكتب لي كود Python\n"
        "• ترجم هذا النص للإنجليزية\n"
        "• أنشئ خطة تسويقية لمشروعي\n"
        "• احل هذه المعادلة الرياضية\n"
        "• لخص هذا الموضوع\n"
        "• اكتب لي قصيدة\n\n"
        "في وضع ⚡ *AutoGPT* أعطني هدفاً كبيراً وسأنفذه خطوة بخطوة تلقائياً!",
        parse_mode="Markdown"
    )

# ─── BUTTONS ───────────────────────────────────────────────────────────────
async def button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid  = query.from_user.id
    data = query.data

    if data == "mode_chat":
        user_mode[uid] = "chat"
        await query.edit_message_text(
            "💬 *وضع المحادثة الذكية مفعّل!*\n\nاكتب أي شيء وسأجيبك 🤖",
            parse_mode="Markdown"
        )

    elif data == "mode_auto":
        user_mode[uid] = "auto"
        await query.edit_message_text(
            "⚡ *وضع AutoGPT مفعّل!*\n\n"
            "أعطني هدفاً كبيراً وسأقوم بـ:\n"
            "1️⃣ تخطيط الخطوات تلقائياً\n"
            "2️⃣ تنفيذ كل خطوة بنفسي\n"
            "3️⃣ إعطائك النتيجة الكاملة\n\n"
            "مثال: *أنشئ خطة عمل كاملة لمتجر إلكتروني*",
            parse_mode="Markdown"
        )

    elif data == "clear":
        user_history[uid] = []
        keyboard = [
            [InlineKeyboardButton("💬 محادثة ذكية", callback_data="mode_chat"),
             InlineKeyboardButton("⚡ AutoGPT", callback_data="mode_auto")]
        ]
        await query.edit_message_text(
            "🗑️ تم مسح المحادثة!\n\nاختر الوضع:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "help":
        await query.edit_message_text(
            "📖 *دليل الاستخدام:*\n\n"
            "💬 /chat — محادثة ذكية\n"
            "⚡ /auto — AutoGPT تلقائي\n"
            "🗑️ /clear — مسح المحادثة\n\n"
            "اكتب أي شيء وسأساعدك! 🤖",
            parse_mode="Markdown"
        )

# ─── COMMANDS ──────────────────────────────────────────────────────────────
async def cmd_auto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user_mode[uid] = "auto"
    await update.message.reply_text(
        "⚡ *وضع AutoGPT مفعّل!*\n\nأعطني هدفاً وسأنفذه تلقائياً 🚀",
        parse_mode="Markdown"
    )

async def cmd_chat(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user_mode[uid] = "chat"
    await update.message.reply_text("💬 وضع المحادثة الذكية مفعّل! اكتب أي شيء 🤖")

async def cmd_clear(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user_history[uid] = []
    await update.message.reply_text("🗑️ تم مسح المحادثة! ابدأ من جديد.")

# ─── MESSAGE HANDLER ───────────────────────────────────────────────────────
async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid  = update.effective_user.id
    text = update.message.text.strip()
    mode = user_mode.get(uid, "chat")

    if not GROQ_API_KEY:
        await update.message.reply_text("⚠️ لم يتم إعداد GROQ_API_KEY في السيرفر!")
        return

    if mode == "auto":
        await run_autogpt(update, uid, text)
    else:
        await run_chat(update, uid, text)

# ─── CHAT ──────────────────────────────────────────────────────────────────
async def run_chat(update, uid, text):
    msg = await update.message.reply_text("⏳ أفكر...")

    if uid not in user_history:
        user_history[uid] = []

    user_history[uid].append({"role": "user", "content": text})

    # احتفظ بآخر 20 رسالة فقط
    if len(user_history[uid]) > 20:
        user_history[uid] = user_history[uid][-20:]

    try:
        reply = await ask_groq(user_history[uid], SYSTEM_CHAT)
        user_history[uid].append({"role": "assistant", "content": reply})
        await msg.delete()

        # قسّم الرسائل الطويلة
        if len(reply) > 4000:
            for i in range(0, len(reply), 4000):
                await update.message.reply_text(reply[i:i+4000])
        else:
            await update.message.reply_text(reply)

    except Exception as e:
        await msg.edit_text(f"⚠️ خطأ: {str(e)[:200]}")

# ─── AUTO GPT ──────────────────────────────────────────────────────────────
async def run_autogpt(update, uid, goal):
    # 1. تخطيط
    plan_msg = await update.message.reply_text("🧠 *AutoGPT يخطط للمهام...*", parse_mode="Markdown")

    try:
        raw = await ask_groq(
            [{"role": "user", "content": goal}],
            SYSTEM_PLANNER,
            600
        )
        clean = raw.strip().replace("```json", "").replace("```", "").strip()
        plan  = json.loads(clean)
        steps = plan.get("steps", [])
    except Exception:
        steps = [{"id": 1, "title": "تنفيذ المهمة", "task": goal}]
        plan  = {"goal": goal, "steps": steps}

    # 2. عرض الخطة
    plan_text = f"📋 *خطة التنفيذ:*\n🎯 _{plan.get('goal', goal)}_\n\n"
    for step in steps:
        plan_text += f"⬜ الخطوة {step['id']}: {step['title']}\n"
    await plan_msg.edit_text(plan_text, parse_mode="Markdown")

    # 3. تنفيذ كل خطوة
    for i, step in enumerate(steps):
        # تحديث حالة الخطة
        status = f"📋 *خطة التنفيذ:*\n🎯 _{plan.get('goal', goal)}_\n\n"
        for j, s in enumerate(steps):
            if j < i:
                status += f"✅ الخطوة {s['id']}: {s['title']}\n"
            elif j == i:
                status += f"⚡ الخطوة {s['id']}: {s['title']} ← *جاري...*\n"
            else:
                status += f"⬜ الخطوة {s['id']}: {s['title']}\n"

        await plan_msg.edit_text(status, parse_mode="Markdown")

        # تنفيذ الخطوة
        try:
            executor_system = "أنت عميل تنفيذ AutoGPT. نفّذ المهمة بدقة وتفصيل باللغة العربية."
            prompt = (
                f"الهدف الكبير: {goal}\n"
                f"مهمتك الآن: {step['title']}\n"
                f"التفاصيل: {step['task']}\n\n"
                f"نفّذ هذه المهمة بشكل كامل ومفصل."
            )
            result = await ask_groq(
                [{"role": "user", "content": prompt}],
                executor_system,
                1500
            )
        except Exception:
            result = "⚠️ فشل تنفيذ هذه الخطوة."

        # إرسال نتيجة الخطوة
        reply = f"✅ *الخطوة {step['id']}: {step['title']}*\n\n{result}"
        if len(reply) > 4000:
            reply = reply[:3990] + "..."
        await update.message.reply_text(reply, parse_mode="Markdown")
        await asyncio.sleep(0.5)

    # 4. إتمام الخطة
    final = f"📋 *خطة التنفيذ:*\n🎯 _{plan.get('goal', goal)}_\n\n"
    for s in steps:
        final += f"✅ الخطوة {s['id']}: {s['title']}\n"
    await plan_msg.edit_text(final, parse_mode="Markdown")

    await update.message.reply_text(
        "🎉 *اكتملت جميع المهام بنجاح!*\n\nهل تريد هدفاً آخر؟ 🚀",
        parse_mode="Markdown"
    )

# ─── MAIN ──────────────────────────────────────────────────────────────────
def main():
    if not TELEGRAM_TOKEN:
        print("❌ TELEGRAM_TOKEN غير موجود!")
        return
    if not GROQ_API_KEY:
        print("❌ GROQ_API_KEY غير موجود!")
        return

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help",  help_cmd))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(CommandHandler("auto",  cmd_auto))
    app.add_handler(CommandHandler("chat",  cmd_chat))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ البوت يعمل!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
