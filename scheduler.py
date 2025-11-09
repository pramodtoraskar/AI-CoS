"""Scheduler for daily routines (morning and evening)."""
import schedule
import time
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from src.orchestrator import Orchestrator
from config import settings


class DailyScheduler:
    """Scheduler for running daily routines."""
    
    def __init__(self):
        """Initialize scheduler."""
        self.orchestrator = Orchestrator()
        self.setup_schedules()
    
    def setup_schedules(self):
        """Set up daily schedules."""
        # Morning routine
        morning_time = settings.morning_routine_time
        schedule.every().day.at(morning_time).do(self.morning_routine)
        print(f"✅ Morning routine scheduled for {morning_time}")
        
        # Evening routine
        evening_time = settings.evening_routine_time
        schedule.every().day.at(evening_time).do(self.evening_routine)
        print(f"✅ Evening routine scheduled for {evening_time}")
    
    def morning_routine(self):
        """Execute morning routine."""
        print(f"[{datetime.now()}] 🌅 Starting morning routine...")
        try:
            brief = self.orchestrator.get_morning_brief()
            
            # Here you could:
            # - Send to Slack
            # - Send email
            # - Save to file
            # - Display in dashboard
            
            print(f"[{datetime.now()}] ✅ Morning brief generated")
            print(f"Date: {brief.get('date')}")
            
            # Example: Save to file
            self._save_brief(brief, "morning")
            
        except Exception as e:
            print(f"[{datetime.now()}] ❌ Error in morning routine: {e}")
    
    def evening_routine(self):
        """Execute evening routine."""
        print(f"[{datetime.now()}] 🌙 Starting evening routine...")
        try:
            summary = self.orchestrator.get_evening_summary()
            
            print(f"[{datetime.now()}] ✅ Evening summary generated")
            print(f"Date: {summary.get('date')}")
            
            # Example: Save to file
            self._save_brief(summary, "evening")
            
        except Exception as e:
            print(f"[{datetime.now()}] ❌ Error in evening routine: {e}")
    
    def _save_brief(self, data: dict, routine_type: str):
        """Save brief/summary to file."""
        from pathlib import Path
        import json
        
        output_dir = Path("./output")
        output_dir.mkdir(exist_ok=True)
        
        filename = output_dir / f"{routine_type}_{datetime.now().date().isoformat()}.json"
        with open(filename, "w") as f:
            json.dump(data, f, indent=2, default=str)
        
        print(f"Saved to {filename}")
    
    def run(self):
        """Run the scheduler (blocking)."""
        print("🔄 Scheduler started. Press Ctrl+C to stop.")
        print(f"Morning routine: {settings.morning_routine_time}")
        print(f"Evening routine: {settings.evening_routine_time}")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\n🛑 Scheduler stopped")
            self.orchestrator.close()


if __name__ == "__main__":
    scheduler = DailyScheduler()
    scheduler.run()

