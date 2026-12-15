from pydantic_settings import BaseSettings,SettingsConfigDict

class Config_Setting(BaseSettings):
    DATABASE_URL:str
    JWT_SECRET_KEY:str
    ALGORITHM:str
    REDIS_HOST:str
    REDIS_PORT:int
    MAIL_USERNAME:str  
    MAIL_PASSWORD:str
    MAIL_FROM:str
    MAIL_PORT:int
    MAIL_SERVER:str
    MAIL_STARTTLS:bool
    MAIL_SSL_TLS:bool
    USER_CREDENTIALS:bool
    TEMPLATE_FOLDER:str
    DOMAIN:str
    GROQ_API_KEY:str
    
    model_config=SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )
    


config_setting=Config_Setting()