import smtplib
from email.message import EmailMessage
from app.config import settings

def enviar_email(destinatario: str, assunto: str, corpo: str) -> bool:
    if not settings.SMTP_HOST:
        print(f"[email] SMTP não configurado. E-mail para {destinatario} não enviado.")
        print(f"[email] Conteúdo:\n{corpo}")
        return False
    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
    msg["To"] = destinatario
    msg.set_content(corpo)
    try:
        if settings.SMTP_USE_SSL:
            server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10)
        else:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10)
            if settings.SMTP_USE_TLS:
                server.starttls()
        if settings.SMTP_USER:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as exc:
        print(f"[email] Falha ao enviar para {destinatario}: {exc}")
        return False
