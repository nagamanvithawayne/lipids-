from dotenv import load_dotenv
from fastapi_mail import ConnectionConfig
import os
load_dotenv()

emailConfig = ConnectionConfig(
        MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
        MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
        MAIL_FROM=os.getenv("MAIL_FROM"),
        MAIL_PORT=int(os.getenv("MAIL_PORT")),
        MAIL_SERVER=os.getenv("MAIL_SERVER"),
        MAIL_TLS=os.getenv("MAIL_TLS") == 'True',
        MAIL_SSL=os.getenv("MAIL_SSL") == 'True',
        USE_CREDENTIALS=os.getenv("USE_CREDENTIALS") == 'True',
        VALIDATE_CERTS=os.getenv("VALIDATE_CERTS") == 'True'
    )