from fastapi_mail import FastMail,MessageSchema,ConnectionConfig
from .config import config_setting
from typing import List
from pathlib import Path
# Get absolute directory of this file (src/)
BASE_DIR = Path(__file__).resolve().parent
import os

# Build absolute path to templates folder
TEMPLATES_DIR = BASE_DIR / config_setting.TEMPLATE_FOLDER

print("FINAL TEMPLATE PATH =", TEMPLATES_DIR)  # DEBUG — MUST SEE THIS

conf=ConnectionConfig(
    MAIL_USERNAME=config_setting.MAIL_USERNAME,
    MAIL_PASSWORD=config_setting.MAIL_PASSWORD,
    MAIL_FROM=config_setting.MAIL_FROM,
    MAIL_PORT=config_setting.MAIL_PORT,
    MAIL_SERVER=config_setting.MAIL_SERVER,
    MAIL_STARTTLS=config_setting.MAIL_STARTTLS,
    MAIL_SSL_TLS=config_setting.MAIL_SSL_TLS,
    USE_CREDENTIALS=config_setting.USER_CREDENTIALS,
    TEMPLATE_FOLDER=str(TEMPLATES_DIR),
    VALIDATE_CERTS=False
    
)
print("TEMPLATES EXISTS:", os.path.exists(f"{TEMPLATES_DIR}/verify_email.html"))
print("LIST TEMPLATES:", os.listdir(TEMPLATES_DIR))
async def send_email(recipients:List[str],subject:str,template_name:str,context:dict):
    
    message=MessageSchema(
        subject=subject,
        recipients=recipients,
        template_body=context,
        subtype="html"
        )
    fm=FastMail(config=conf)
    await fm.send_message(message=message,template_name=template_name)