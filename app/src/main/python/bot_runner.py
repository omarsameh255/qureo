# -*- coding: utf-8 -*-
"""
Qureo Telegram Bot Runner for Android (Chaquopy) & Standalone Testing.
Runs the main solver bot and dispatches completion alerts via a second Telegram bot.
"""

import html
import os
import re
import threading
import time
import requests
import telebot

import config
import solver_engine

WELCOME_TEXT = (
    "🏆 <b>مرحباً بك في بوت Qureo Auto Solver 2026</b> 🚀\n\n"
    "أداة الحل التلقائي المباشر والشامل لمنصة كوريو (عربي + إنجليزي)\n"
    "حل كامل لجميع الـ 42 فصلاً بدرجة 100% وألماس كامل (5/5 💎)\n\n"
    "━━━━━━━━━━━━━━━━━━━\n"
    "📌 <b>طريقة الاستخدام:</b>\n"
    "أرسل كود الطالب وكلمة المرور في رسالة واحدة بالشكل ده:\n\n"
    "<code>كود_الطالب كلمة_المرور</code>\n\n"
    "💡 <b>مثال لحل الأكونت بالكامل (من 1 إلى 42):</b>\n"
    "<code>123456789 Password123</code>\n\n"
    "💡 <b>مثال لتحديد فصول معينة (مثلاً من 1 إلى 10):</b>\n"
    "<code>123456789 Password123 1 10</code>\n"
    "━━━━━━━━━━━━━━━━━━━"
)

_active_locks = set()
_lock_mutex = threading.Lock()
_state_mutex = threading.Lock()
_stop_event = threading.Event()
_current_bot = None


def _emit_log(log_callback, msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    if log_callback is not None:
        try:
            if hasattr(log_callback, "onLog"):
                log_callback.onLog(line)
            elif callable(log_callback):
                log_callback(line)
            return
        except Exception:
            pass
    print(line, flush=True)


def _emit_solved(solved_callback, student_id):
    if solved_callback is None:
        return
    try:
        if hasattr(solved_callback, "onSolved"):
            solved_callback.onSolved(str(student_id))
        elif callable(solved_callback):
            solved_callback(str(student_id))
    except Exception:
        pass


def extract_credentials(text):
    words = (text or "").strip().split()
    student_id = None
    for w in words:
        clean_w = re.sub(r'\D', '', w)
        if 7 <= len(clean_w) <= 12 and w.strip(':=').isdigit():
            student_id = clean_w
            break

    if not student_id:
        return None, None, 1, 42

    remaining = [
        w for w in words
        if w != student_id and not re.match(
            r'^(?:كود|طالب|حساب|باسورد|كلمة|المرور|الباسورد|حل|شغل|احسب|pass|code|user)[:=]?$',
            w,
            re.IGNORECASE,
        )
    ]
    password = remaining[0] if remaining else None

    start_ch = 1
    end_ch = 42
    nums = [int(w) for w in remaining[1:] if w.isdigit() and int(w) <= 42]
    if len(nums) == 1:
        start_ch = nums[0]
    elif len(nums) >= 2:
        start_ch = nums[0]
        end_ch = nums[1]

    return student_id, password, start_ch, end_ch


def safe_edit_message(bot, chat_id, message_id, text, use_html=True):
    """Safely edit message with HTML, falling back to plain text if Telegram fails to parse."""
    try:
        if use_html:
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, parse_mode="HTML")
        else:
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, parse_mode=None)
    except Exception:
        try:
            clean_text = (
                text.replace("<b>", "")
                .replace("</b>", "")
                .replace("<code>", "")
                .replace("</code>", "")
            )
            bot.edit_message_text(clean_text, chat_id=chat_id, message_id=message_id, parse_mode=None)
        except Exception:
            pass


def notify_admin_solved(
    notify_bot_token,
    notify_chat_id,
    tg_user,
    student_id,
    result,
    start_ch,
    end_ch,
    elapsed,
    log_callback=None,
):
    """Send completion notification to admin using the secondary notification bot."""
    token = (notify_bot_token or "").strip()
    if not token or not notify_chat_id:
        _emit_log(log_callback, "⚠️ إشعار الإدارة غير مفعّل (التوكن أو المعرف فارغ).")
        return False

    try:
        chat_id_val = int(str(notify_chat_id).strip())
    except ValueError:
        _emit_log(log_callback, f"⚠️ معرف الإشعارات غير صالح: {notify_chat_id}")
        return False

    tg_id = getattr(tg_user, "id", None) if tg_user is not None else None
    first_name = (getattr(tg_user, "first_name", "") or "") if tg_user is not None else ""
    last_name = (getattr(tg_user, "last_name", "") or "") if tg_user is not None else ""
    full_name = f"{first_name} {last_name}".strip() or "غير معروف"
    username = getattr(tg_user, "username", None) if tg_user is not None else None
    user_handle = f"@{username}" if username else "بدون يوزرنيم"

    d_total = result.get("total_diamonds", 0)
    d_max = result.get("max_diamonds", 0)
    pct = int((d_total / d_max) * 100) if d_max > 0 else 100
    lang_name = result.get("language", "غير معروف")
    total_chapters = result.get("total_chapters", max(1, end_ch - start_ch + 1))

    msg_text = (
        "🔔 <b>إشعار: تم حل حساب جديد عبر البوت!</b> ✅\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>المستخدم:</b> {html.escape(full_name)} ({html.escape(user_handle)})\n"
        f"🆔 <b>Telegram ID:</b> <code>{tg_id if tg_id is not None else 'N/A'}</code>\n"
        f"🎓 <b>كود الطالب:</b> <code>{html.escape(str(student_id))}</code>\n"
        f"🌐 <b>لغة الكورس:</b> {html.escape(str(lang_name))}\n"
        f"📚 <b>الفصول:</b> من {start_ch} إلى {end_ch} ({total_chapters} فصل)\n"
        f"💎 <b>الألماس:</b> <code>{d_total}/{d_max}</code> ({pct}%)\n"
        f"⏱️ <b>الوقت المستغرق:</b> {elapsed:.1f} ثانية"
    )

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id_val,
        "text": msg_text,
        "parse_mode": "HTML",
    }

    try:
        resp = requests.post(url, json=payload, timeout=15)
        data = {}
        try:
            data = resp.json()
        except Exception:
            pass

        if resp.status_code == 200 and data.get("ok"):
            _emit_log(
                log_callback,
                f"📩 تم إرسال إشعار الحل إلى {chat_id_val} للحساب {student_id}.",
            )
            return True

        desc = data.get("description") or resp.text or f"HTTP {resp.status_code}"
        _emit_log(
            log_callback,
            f"⚠️ فشل إرسال إشعار الإدارة ({chat_id_val}): {desc} "
            "(تأكد من إرسال /start لبوت الإشعارات أولاً)",
        )
        return False
    except Exception as exc:
        _emit_log(log_callback, f"⚠️ خطأ اتصال أثناء إرسال إشعار الإدارة: {exc}")
        return False


def create_bot(
    bot_token,
    notify_bot_token,
    notify_chat_id,
    log_callback=None,
    solved_callback=None,
):
    bot = telebot.TeleBot(bot_token)

    @bot.message_handler(commands=["start", "help"])
    def send_welcome(message):
        try:
            bot.reply_to(message, WELCOME_TEXT, parse_mode="HTML")
        except Exception:
            plain = (
                WELCOME_TEXT.replace("<b>", "")
                .replace("</b>", "")
                .replace("<code>", "")
                .replace("</code>", "")
            )
            bot.reply_to(message, plain)

    @bot.message_handler(func=lambda msg: bool(getattr(msg, "text", None)))
    def handle_solve_request(message):
        user_tg_id = message.from_user.id if message.from_user else None
        if config.ALLOWED_USER_IDS and user_tg_id not in config.ALLOWED_USER_IDS:
            bot.reply_to(message, "⛔ عذراً، هذا البوت خاص وغير مصرح لك باستخدامه.")
            return

        text = (message.text or "").strip()
        student_id, password, start_ch, end_ch = extract_credentials(text)

        if not student_id or not password:
            bot.reply_to(
                message,
                "⚠️ صيغة غير صحيحة!\nيرجى إرسال: <code>كود_الطالب كلمة_المرور</code>\n\nمثال:\n<code>123456789 Password123</code>",
                parse_mode="HTML",
            )
            return

        if start_ch > end_ch:
            start_ch, end_ch = end_ch, start_ch

        with _lock_mutex:
            if student_id in _active_locks:
                bot.reply_to(
                    message,
                    f"⚠️ جاري حل الحساب <code>{html.escape(student_id)}</code> حالياً بالفعل! يرجى الانتظار لحين الانتهاء.",
                    parse_mode="HTML",
                )
                return
            _active_locks.add(student_id)

        masked_pwd = (
            (password[:1] + "*" * (len(password) - 2) + password[-1:])
            if len(password) > 2
            else "**"
        )

        _emit_log(
            log_callback,
            f"📥 طلب جديد: {student_id} | الفصول {start_ch}-{end_ch} | من المستخدم {user_tg_id}",
        )

        status_msg = bot.reply_to(
            message,
            f"⏳ <b>تم استلام الطلب للحساب:</b> <code>{html.escape(student_id)}</code>\n"
            f"🔑 <b>كلمة المرور المستلمة:</b> <code>{html.escape(masked_pwd)}</code> ({len(password)} خانات)\n"
            f"🎯 الفصول المطلوبة: من {start_ch} إلى {end_ch}\n"
            f"🚀 جاري الاتصال بمنصة كوريو...",
            parse_mode="HTML",
        )

        def worker():
            t_start = time.time()
            last_edit_time = [0.0]
            last_rendered_text = [""]

            def on_progress(progress_text):
                now = time.time()
                if (
                    now - last_edit_time[0] >= 2.0
                    or "🎉" in progress_text
                    or "✅ تم الدخول" in progress_text
                ):
                    full_text = f"👤 <b>الحساب:</b> <code>{html.escape(student_id)}</code>\n\n{html.escape(progress_text)}"
                    if full_text != last_rendered_text[0]:
                        last_edit_time[0] = now
                        last_rendered_text[0] = full_text
                        threading.Thread(
                            target=safe_edit_message,
                            args=(bot, message.chat.id, status_msg.message_id, full_text, True),
                            daemon=True,
                        ).start()

            try:
                result = solver_engine.run_solver(
                    user=student_id,
                    pwd=password,
                    start_ch=start_ch,
                    end_ch=end_ch,
                    callback=on_progress,
                )
                elapsed = time.time() - t_start

                if result.get("success"):
                    d_total = result["total_diamonds"]
                    d_max = result["max_diamonds"]
                    pct = int((d_total / d_max) * 100) if d_max > 0 else 100
                    summary = (
                        f"🎉 <b>تم إكمال الحل بنجاح تام!</b> 🏆\n"
                        f"━━━━━━━━━━━━━━━━━━━\n"
                        f"👤 <b>كود الطالب:</b> <code>{html.escape(student_id)}</code>\n"
                        f"🌐 <b>لغة الكورس:</b> {html.escape(result['language'])}\n"
                        f"🎯 <b>الفصول المحلولة:</b> من {start_ch} إلى {end_ch} ({result['total_chapters']} فصل)\n"
                        f"💎 <b>إجمالي الألماس:</b> <code>{d_total}/{d_max}</code> ({pct}% Perfect)\n"
                        f"⏱️ <b>الوقت المستغرق:</b> {elapsed:.1f} ثانية فقط ⚡\n"
                        f"━━━━━━━━━━━━━━━━━━━\n"
                        f"⭐ جميع الإجابات اعتُمدت وحُفظت تلقائياً."
                    )
                    safe_edit_message(bot, message.chat.id, status_msg.message_id, summary, use_html=True)
                    _emit_log(
                        log_callback,
                        f"✅ تم حل {student_id} ({d_total}/{d_max} 💎) في {elapsed:.1f}ث.",
                    )

                    _emit_solved(solved_callback, student_id)

                    # Notify admin via secondary bot in background so polling/worker never block
                    threading.Thread(
                        target=notify_admin_solved,
                        args=(
                            notify_bot_token,
                            notify_chat_id,
                            message.from_user,
                            student_id,
                            result,
                            start_ch,
                            end_ch,
                            elapsed,
                            log_callback,
                        ),
                        daemon=True,
                    ).start()
                else:
                    err = result.get("error", "حدث خطأ غير معروف")
                    err_text = (
                        f"❌ <b>فشل حل الحساب:</b> <code>{html.escape(student_id)}</code>\n\n"
                        f"السبب: {html.escape(err)}\n"
                        f"يرجى التأكد من صحة كود الطالب وكلمة المرور والمحاولة مرة أخرى."
                    )
                    safe_edit_message(bot, message.chat.id, status_msg.message_id, err_text, use_html=True)
                    _emit_log(log_callback, f"❌ فشل {student_id}: {err}")
            except Exception as exc:
                safe_edit_message(
                    bot,
                    message.chat.id,
                    status_msg.message_id,
                    f"❌ حدث خطأ غير متوقع أثناء المعالجة: {html.escape(str(exc))}",
                    use_html=False,
                )
                _emit_log(log_callback, f"❌ استثناء غير متوقع للحساب {student_id}: {exc}")
            finally:
                with _lock_mutex:
                    _active_locks.discard(student_id)

        threading.Thread(target=worker, daemon=True).start()

    return bot


def start_bot(
    bot_token=None,
    notify_bot_token=None,
    notify_chat_id=None,
    data_dir=None,
    log_callback=None,
    solved_callback=None,
):
    global _current_bot

    if data_dir:
        os.environ["QUREO_DATA_DIR"] = str(data_dir)
        solver_engine.load_answers_cache()
        solver_engine.load_lectures_cache()

    main_token = (bot_token or os.environ.get("BOT_TOKEN") or config.BOT_TOKEN).strip()
    n_token = (
        notify_bot_token
        or os.environ.get("NOTIFY_BOT_TOKEN")
        or config.NOTIFY_BOT_TOKEN
    ).strip()
    n_chat_id = (
        notify_chat_id
        if notify_chat_id not in (None, "")
        else (os.environ.get("NOTIFY_CHAT_ID") or config.NOTIFY_CHAT_ID)
    )

    if not main_token:
        _emit_log(log_callback, "❌ توكن البوت الرئيسي فارغ!")
        return

    stop_bot()
    _stop_event.clear()

    _emit_log(log_callback, "🚀 جاري تشغيل البوت على الهاتف...")

    while not _stop_event.is_set():
        try:
            bot = create_bot(
                bot_token=main_token,
                notify_bot_token=n_token,
                notify_chat_id=n_chat_id,
                log_callback=log_callback,
                solved_callback=solved_callback,
            )
            with _state_mutex:
                _current_bot = bot

            me = bot.get_me()
            _emit_log(
                log_callback,
                f"✅ تم الاتصال بنجاح! البوت: @{me.username} ({me.first_name})",
            )
            _emit_log(
                log_callback,
                f"🔔 بوت الإشعارات مفعّل لإرسال التنبيهات إلى ID: {n_chat_id}",
            )

            bot.infinity_polling(
                timeout=20,
                long_polling_timeout=20,
                skip_pending=False,
            )
        except Exception as exc:
            if _stop_event.is_set():
                break
            _emit_log(log_callback, f"⚠️ انقطع الاتصال ({exc})، إعادة المحاولة خلال 3 ثوانٍ...")
            _stop_event.wait(3.0)
        finally:
            with _state_mutex:
                if _current_bot is not None:
                    _current_bot = None

    _emit_log(log_callback, "🛑 تم إيقاف البوت.")


def stop_bot():
    global _current_bot
    _stop_event.set()
    with _state_mutex:
        bot = _current_bot
        _current_bot = None
    if bot is not None:
        try:
            bot.stop_polling()
        except Exception:
            pass


if __name__ == "__main__":
    start_bot()
