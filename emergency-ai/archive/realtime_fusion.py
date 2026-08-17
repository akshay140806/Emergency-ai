from fusion_system import EmergencyFusionSystem, EmergencyReport
from datetime import datetime
import time

class RealtimeFusionSystem(EmergencyFusionSystem):
    """Real-time emergency fusion with streaming input"""
    
    def __init__(self, batch_interval=5):
        super().__init__()
        self.batch_interval = batch_interval  # seconds
        self.pending_reports = []
        self.last_process_time = time.time()
    
    def add_report(self, source_type, content, metadata=None):
        """Add report to pending queue"""
        report = self.ingest_report(source_type, content, metadata)
        self.pending_reports.append(report)
        
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] NEW REPORT")
        print(f"  Source: {source_type}")
        print(f"  Content: {content[:60]}...")
        print(f"  Type: {report.incident_type.upper()}")
        print(f"  Location: {report.location}")
        print(f"  Severity: {report.severity_score}/100")
        
        # Auto-process if batch interval reached
        if time.time() - self.last_process_time >= self.batch_interval:
            self.process_pending()
    
    def process_pending(self):
        """Process all pending reports"""
        if not self.pending_reports:
            return
        
        print(f"\n{'='*80}")
        print(f"PROCESSING {len(self.pending_reports)} PENDING REPORTS...")
        print(f"{'='*80}")
        
        # Process batch
        incidents = self.process_batch(self.pending_reports)
        
        # Clear pending
        self.pending_reports = []
        self.last_process_time = time.time()
        
        # Display results
        self.display_incidents()
        
        return incidents
    
    def simulate_realtime(self, test_reports, delay=2):
        """Simulate real-time report ingestion"""
        print("\n" + "="*80)
        print("REAL-TIME EMERGENCY FUSION SYSTEM - SIMULATION")
        print("="*80)
        print(f"Batch Interval: {self.batch_interval} seconds")
        print(f"Report Delay: {delay} seconds")
        print("="*80)
        
        for i, (source, content) in enumerate(test_reports, 1):
            print(f"\n>>> Ingesting Report {i}/{len(test_reports)}")
            self.add_report(source, content)
            time.sleep(delay)
        
        # Process any remaining
        if self.pending_reports:
            self.process_pending()
        
        # Export final results
        filepath = self.export_json("realtime_incidents.json")
        print(f"\nFinal results exported to: {filepath}")

if __name__ == "__main__":
    # Test data
    test_reports = [
        ('text', 'Accident near Anna Nagar, 2 injured'),
        ('voice', 'Bike crash Anna Nagar signal, people bleeding'),
        ('text', 'Fire in T Nagar building, smoke visible'),
        ('voice', 'Major fire T Nagar, 3rd floor burning'),
        ('text', 'Robbery at Velachery ATM, suspect armed'),
        ('voice', 'Help needed Anna Nagar accident, ambulance required'),
    ]
    
    # Run simulation
    system = RealtimeFusionSystem(batch_interval=5)
    system.simulate_realtime(test_reports, delay=1)
