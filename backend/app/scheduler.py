from apscheduler.schedulers.background import BackgroundScheduler
from app.services.sync_service import sync_all_data
from app.config import settings

def _run_daily_sync():
    print("Starting scheduled daily data sync...")
    result = sync_all_data()
    print("Scheduled daily data sync completed:", result)

scheduler = BackgroundScheduler()

def start_scheduler():
    scheduler.add_job(
        _run_daily_sync, 
        'cron', 
        hour=settings.SYNC_CRON_HOUR,
        id='daily_external_data_sync',
        replace_existing=True
    )
    scheduler.start()

def stop_scheduler():
    scheduler.shutdown(wait=False)
