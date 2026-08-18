import subprocess
import sys
from pathlib import Path

from apscheduler.schedulers.blocking import BlockingScheduler


class Scheduler:
    def __init__(self, config):
        self.config = config
        self.scheduler = BlockingScheduler(timezone='Asia/Shanghai')
        self.main_script = Path(__file__).parent.parent / 'main.py'

    def run_main(self):
        subprocess.run([sys.executable, str(self.main_script)], check=False)

    def start(self):
        self.scheduler.add_job(
            self.run_main,
            trigger='cron',
            hour=22,
            minute=0,
            second=0,
            id='daily_generation',
            name='每日22点执行生成任务',
        )
        print("Scheduler started. Job will run daily at 22:00.")
        self.scheduler.start()

    def stop(self):
        self.scheduler.shutdown()
