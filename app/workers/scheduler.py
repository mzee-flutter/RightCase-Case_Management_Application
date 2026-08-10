
from apscheduler.schedulers.background import BackgroundScheduler

from app.services.notification_cron import process_hearing_notifications
from app.core.notification_settings import CRON_POLL_INTERVAL_SECONDS

_scheduler = BackgroundScheduler()


def start_notification_scheduler():
    _scheduler.add_job(
        process_hearing_notifications,
        "interval",
        seconds=CRON_POLL_INTERVAL_SECONDS,
        id="hearing_notifications",
        replace_existing=True,
    )
    _scheduler.start()