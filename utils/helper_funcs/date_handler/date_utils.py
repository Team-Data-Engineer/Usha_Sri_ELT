"""Date / time helpers and run ids."""
import sys
import uuid
from datetime import datetime, timezone


def now_utc():
    return datetime.now(timezone.utc)


def today_str(fmt="%Y-%m-%d"):
    return now_utc().strftime(fmt)


def make_run_id(prefix="cust"):
    """Example: cust_20261126_160205_a1b2c3"""
    return f"{prefix}_{now_utc().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"


def get_run_id():
    """Uses --run_id from the job parameters, so every task of one job run
    shares the same id. Otherwise makes a new one (manual runs).
    Job task parameters: ["--run_id", "{{job.run_id}}"]
    """
    if "--run_id" in sys.argv:
        position = sys.argv.index("--run_id")
        if position + 1 < len(sys.argv):
            return sys.argv[position + 1]
    return make_run_id()
