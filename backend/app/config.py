from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+pymysql://root:root@localhost/npd"
    EXTERNAL_DB_URL: str = "mysql+pymysql://root:root@localhost/external_db"
    SP_EAN_NAME: str = "sp_GetEANData"
    SP_PM_NAME: str = "sp_GetPMData"
    SP_RM_NAME: str = "sp_GetRMData"
    SYNC_CRON_HOUR: int = 0
    SECRET_KEY: str = "your-secret-key-here"
    DEBUG: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
