import os


# ── Toggle for fast local/dev testing ─────────────────────────────
# Set NOTIFICATION_TESTING_MODE=true in your .env to use short offsets
# instead of the real 1-day/2-hour production offsets. No code changes
# needed to flip between test and prod behaviour.
# Used only when the lawyer hasn't specified an exact hearing time — most
# hearings are date-only cause-list entries, so we anchor them to a fixed,
# consistent local time rather than whatever a date picker defaulted to.
DEFAULT_HEARING_HOUR_LOCAL = int(os.getenv("DEFAULT_HEARING_HOUR_LOCAL", "9"))
APP_LOCAL_TIMEZONE = os.getenv("APP_LOCAL_TIMEZONE", "Asia/Karachi")


_TESTING_MODE = os.getenv("NOTIFICATION_TESTING_MODE").lower() == "true"

if _TESTING_MODE:
    HEARING_DAY_BEFORE_MINUTES = int(os.getenv("TEST_DAY_BEFORE_MINUTES", "4"))
    HEARING_HOUR_BEFORE_MINUTES = int(os.getenv("TEST_HOUR_BEFORE_MINUTES", "2"))
else:
    HEARING_DAY_BEFORE_MINUTES = 24 * 60   # 1 day before
    HEARING_HOUR_BEFORE_MINUTES = 120      # 2 hours before

# How often the background job polls for due notifications.
CRON_POLL_INTERVAL_SECONDS = int(os.getenv("NOTIFICATION_CRON_INTERVAL_SECONDS", "60"))