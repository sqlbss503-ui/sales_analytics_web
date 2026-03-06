import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Analytics Database Connection
    ANALYTICS_SERVER = os.getenv('ANALYTICS_SERVER', 'localhost')
    ANALYTICS_DATABASE = os.getenv('ANALYTICS_DATABASE', 'SalesAnalytics')
    ANALYTICS_USER = os.getenv('ANALYTICS_USER', 'sa')
    ANALYTICS_PASSWORD = os.getenv('ANALYTICS_PASSWORD', '')
    
    CONNECTION_STRING = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={ANALYTICS_SERVER};DATABASE={ANALYTICS_DATABASE};UID={ANALYTICS_USER};PWD={ANALYTICS_PASSWORD}'
    
    # App settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = True