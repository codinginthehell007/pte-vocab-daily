"""Daily email (Gmail SMTP with an App Password; free)."""
import smtplib
import ssl
from email.message import EmailMessage
from html import escape

from .config import Settings
from .models import Word


def build_daily_email(words: list[Word], link: str, day_label: str) -> tuple[str, str, str]:
    subject = f"[PTE Vocab] 10 từ mới hôm nay ({day_label})"
    lines, items = [], []
    for i, w in enumerate(words, 1):
        definition = w.meanings[0]["definition"] if w.meanings else ""
        lines.append(f"{i}. {w.headword} {w.ipa} - {definition}".rstrip(" -"))
        items.append(f"<li><b>{escape(w.headword)}</b> <span style='color:#666'>{escape(w.ipa)}</span>"
                     f"<br><small>{escape(definition)}</small></li>")
    text = "Chào buổi sáng! Từ mới hôm nay:\n\n" + "\n".join(lines) + f"\n\nHọc ngay: {link}\n"
    html = (f"<p>Chào buổi sáng! Đây là {len(words)} từ mới hôm nay:</p><ol>{''.join(items)}</ol>"
            f"<p><a href='{escape(link)}' style='background:#2563eb;color:#fff;padding:10px 16px;"
            f"border-radius:6px;text-decoration:none'>Học ngay</a></p>")
    return subject, text, html


def send_email(cfg: Settings, subject: str, text: str, html: str) -> None:
    if not (cfg.smtp_user and cfg.smtp_password and cfg.mail_to):
        raise RuntimeError("Email not configured: set SMTP_USER, SMTP_PASSWORD and MAIL_TO")
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, cfg.smtp_user, cfg.mail_to
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")
    with smtplib.SMTP_SSL(cfg.smtp_host, cfg.smtp_port, context=ssl.create_default_context(), timeout=20) as smtp:
        smtp.login(cfg.smtp_user, cfg.smtp_password)
        smtp.send_message(msg)
