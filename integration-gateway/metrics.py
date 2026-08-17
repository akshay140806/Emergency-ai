"""
Metrics and Monitoring for Emergency AI Gateway
Provides Prometheus-compatible metrics and performance monitoring
"""

from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import time


class MetricsCollector:
    """Collects and aggregates system metrics"""
    
    def __init__(self):
        """Initialize metrics collector"""
        self.start_time = datetime.now()
        
        # Counter metrics
        self.incident_count: int = 0
        self.report_count: int = 0
        self.user_reports: int = 0
        self.voice_reports: int = 0
        self.image_reports: int = 0
        self.text_reports: int = 0
        
        # Status counters
        self.incidents_by_status: Dict[str, int] = defaultdict(int)
        self.incidents_by_type: Dict[str, int] = defaultdict(int)
        
        # Performance metrics
        self.request_count: int = 0
        self.error_count: int = 0
        self.ml_backend_errors: int = 0
        self.total_response_time: float = 0.0
        self.response_times: list = []
        
        # WebSocket metrics
        self.websocket_connections: int = 0
        self.websocket_messages_sent: int = 0
        
        # ML Backend metrics
        self.ml_calls: int = 0
        self.ml_errors: int = 0
        self.ml_total_time: float = 0.0
        
        # Cache metrics
        self.duplicate_checks: int = 0
        self.duplicates_found: int = 0
    
    def record_incident_created(self, incident_type: str, status: str = "PENDING") -> None:
        """Record a new incident"""
        self.incident_count += 1
        self.report_count += 1
        self.incidents_by_type[incident_type] = self.incidents_by_type.get(incident_type, 0) + 1
        self.incidents_by_status[status] = self.incidents_by_status.get(status, 0) + 1
    
    def record_report(self, source: str) -> None:
        """Record emergency report by source"""
        if source == "text":
            self.text_reports += 1
        elif source == "voice":
            self.voice_reports += 1
        elif source == "image":
            self.image_reports += 1
        self.user_reports += 1
    
    def record_request(self, method: str, endpoint: str, duration_ms: float, status_code: int = 200) -> None:
        """Record API request"""
        self.request_count += 1
        self.response_times.append({
            "method": method,
            "endpoint": endpoint,
            "duration_ms": duration_ms,
            "status_code": status_code,
            "timestamp": datetime.now()
        })
        self.total_response_time += duration_ms
        
        if status_code >= 400:
            self.error_count += 1
    
    def record_ml_call(self, duration_ms: float, success: bool = True) -> None:
        """Record ML backend call"""
        self.ml_calls += 1
        self.ml_total_time += duration_ms
        
        if not success:
            self.ml_errors += 1
            self.error_count += 1
    
    def record_websocket_connection(self, namespace: str) -> None:
        """Record WebSocket connection"""
        self.websocket_connections += 1
    
    def record_websocket_message(self) -> None:
        """Record WebSocket message sent"""
        self.websocket_messages_sent += 1
    
    def record_duplicate_check(self, is_duplicate: bool = False) -> None:
        """Record duplicate detection"""
        self.duplicate_checks += 1
        if is_duplicate:
            self.duplicates_found += 1
    
    def record_incident_status_update(self, old_status: str, new_status: str) -> None:
        """Record incident status change"""
        if old_status in self.incidents_by_status:
            self.incidents_by_status[old_status] -= 1
        self.incidents_by_status[new_status] = self.incidents_by_status.get(new_status, 0) + 1
    
    def get_average_response_time(self) -> float:
        """Calculate average response time in milliseconds"""
        if self.request_count == 0:
            return 0.0
        return self.total_response_time / self.request_count
    
    def get_average_ml_response_time(self) -> float:
        """Calculate average ML backend response time"""
        if self.ml_calls == 0:
            return 0.0
        return self.ml_total_time / self.ml_calls
    
    def get_error_rate(self) -> float:
        """Calculate error rate as percentage"""
        if self.request_count == 0:
            return 0.0
        return (self.error_count / self.request_count) * 100
    
    def get_ml_error_rate(self) -> float:
        """Calculate ML backend error rate"""
        if self.ml_calls == 0:
            return 0.0
        return (self.ml_errors / self.ml_calls) * 100
    
    def get_uptime(self) -> str:
        """Calculate uptime since start"""
        delta = datetime.now() - self.start_time
        days = delta.days
        hours = delta.seconds // 3600
        minutes = (delta.seconds % 3600) // 60
        
        if days > 0:
            return f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def get_recent_requests(self, limit: int = 20) -> list:
        """Get recent requests (last N)"""
        return self.response_times[-limit:]
    
    def get_slow_requests(self, threshold_ms: float = 1000, limit: int = 10) -> list:
        """Get requests slower than threshold"""
        slow = [r for r in self.response_times if r["duration_ms"] > threshold_ms]
        return slow[-limit:]


class PrometheusMetricsFormatter:
    """Formats metrics in Prometheus format"""
    
    @staticmethod
    def format_metrics(metrics: MetricsCollector) -> str:
        """Format all metrics in Prometheus text format"""
        
        output = []
        
        # HELP and TYPE comments
        output.append("# HELP emergency_ai_incidents_total Total incidents processed")
        output.append("# TYPE emergency_ai_incidents_total counter")
        output.append(f"emergency_ai_incidents_total {metrics.incident_count}")
        
        output.append("\n# HELP emergency_ai_reports_total Total reports submitted")
        output.append("# TYPE emergency_ai_reports_total counter")
        output.append(f"emergency_ai_reports_total {{source=\"text\"}} {metrics.text_reports}")
        output.append(f"emergency_ai_reports_total {{source=\"voice\"}} {metrics.voice_reports}")
        output.append(f"emergency_ai_reports_total {{source=\"image\"}} {metrics.image_reports}")
        
        output.append("\n# HELP emergency_ai_incidents_by_type Incidents by type")
        output.append("# TYPE emergency_ai_incidents_by_type gauge")
        for incident_type, count in metrics.incidents_by_type.items():
            output.append(f'emergency_ai_incidents_by_type{{type="{incident_type}"}} {count}')
        
        output.append("\n# HELP emergency_ai_incidents_by_status Incidents by status")
        output.append("# TYPE emergency_ai_incidents_by_status gauge")
        for status, count in metrics.incidents_by_status.items():
            output.append(f'emergency_ai_incidents_by_status{{status="{status}"}} {count}')
        
        output.append("\n# HELP emergency_ai_http_requests_total Total HTTP requests")
        output.append("# TYPE emergency_ai_http_requests_total counter")
        output.append(f"emergency_ai_http_requests_total {metrics.request_count}")
        
        output.append("\n# HELP emergency_ai_http_errors_total Total HTTP errors")
        output.append("# TYPE emergency_ai_http_errors_total counter")
        output.append(f"emergency_ai_http_errors_total {metrics.error_count}")
        
        output.append("\n# HELP emergency_ai_http_response_time_ms Average response time")
        output.append("# TYPE emergency_ai_http_response_time_ms gauge")
        output.append(f"emergency_ai_http_response_time_ms {metrics.get_average_response_time():.2f}")
        
        output.append("\n# HELP emergency_ai_http_error_rate_percent Error rate percentage")
        output.append("# TYPE emergency_ai_http_error_rate_percent gauge")
        output.append(f"emergency_ai_http_error_rate_percent {metrics.get_error_rate():.2f}")
        
        output.append("\n# HELP emergency_ai_ml_calls_total Total ML backend calls")
        output.append("# TYPE emergency_ai_ml_calls_total counter")
        output.append(f"emergency_ai_ml_calls_total {metrics.ml_calls}")
        
        output.append("\n# HELP emergency_ai_ml_errors_total Total ML backend errors")
        output.append("# TYPE emergency_ai_ml_errors_total counter")
        output.append(f"emergency_ai_ml_errors_total {metrics.ml_errors}")
        
        output.append("\n# HELP emergency_ai_ml_response_time_ms Average ML response time")
        output.append("# TYPE emergency_ai_ml_response_time_ms gauge")
        output.append(f"emergency_ai_ml_response_time_ms {metrics.get_average_ml_response_time():.2f}")
        
        output.append("\n# HELP emergency_ai_ml_error_rate_percent ML error rate")
        output.append("# TYPE emergency_ai_ml_error_rate_percent gauge")
        output.append(f"emergency_ai_ml_error_rate_percent {metrics.get_ml_error_rate():.2f}")
        
        output.append("\n# HELP emergency_ai_websocket_connections Current WebSocket connections")
        output.append("# TYPE emergency_ai_websocket_connections gauge")
        output.append(f"emergency_ai_websocket_connections {metrics.websocket_connections}")
        
        output.append("\n# HELP emergency_ai_websocket_messages_total Total WebSocket messages sent")
        output.append("# TYPE emergency_ai_websocket_messages_total counter")
        output.append(f"emergency_ai_websocket_messages_total {metrics.websocket_messages_sent}")
        
        output.append("\n# HELP emergency_ai_duplicates_detected Duplicate incidents detected")
        output.append("# TYPE emergency_ai_duplicates_detected counter")
        output.append(f"emergency_ai_duplicates_detected {metrics.duplicates_found}")
        
        output.append("\n# HELP emergency_ai_uptime_seconds Uptime in seconds")
        output.append("# TYPE emergency_ai_uptime_seconds gauge")
        uptime_seconds = (datetime.now() - metrics.start_time).total_seconds()
        output.append(f"emergency_ai_uptime_seconds {uptime_seconds}")
        
        return "\n".join(output)


class MetricsDashboard:
    """Human-readable metrics dashboard"""
    
    @staticmethod
    def format_dashboard(metrics: MetricsCollector) -> str:
        """Format metrics as ASCII dashboard"""
        
        dashboard = f"""
╔╦════════════════════════════════════════════════════════════════╦╗
║║         EMERGENCY AI GATEWAY - METRICS DASHBOARD               ║║
╚╩════════════════════════════════════════════════════════════════╩╝

📊 SYSTEM STATUS
├─ Uptime:                    {metrics.get_uptime()}
├─ Status:                    {'🟢 Healthy' if metrics.get_error_rate() < 5 else '🟡 Degraded' if metrics.get_error_rate() < 10 else '🔴 Unhealthy'}
└─ Error Rate:                {metrics.get_error_rate():.2f}%

📋 INCIDENTS
├─ Total Processed:           {metrics.incident_count}
├─ By Status:
│  ├─ Pending:               {metrics.incidents_by_status.get('PENDING', 0)}
│  ├─ In Progress:           {metrics.incidents_by_status.get('IN_PROGRESS', 0)}
│  └─ Resolved:              {metrics.incidents_by_status.get('RESOLVED', 0)}
└─ By Type:
   ├─ Medical:               {metrics.incidents_by_type.get('MEDICAL', 0)}
   ├─ Fire:                  {metrics.incidents_by_type.get('FIRE', 0)}
   ├─ Accident:              {metrics.incidents_by_type.get('ACCIDENT', 0)}
   └─ Other:                 {sum(v for k, v in metrics.incidents_by_type.items() if k not in ['MEDICAL', 'FIRE', 'ACCIDENT'])}

📬 REPORTS
├─ Total Submitted:           {metrics.user_reports}
├─ By Channel:
│  ├─ Text:                  {metrics.text_reports}
│  ├─ Voice:                 {metrics.voice_reports}
│  └─ Image:                 {metrics.image_reports}

🌐 HTTP API
├─ Total Requests:            {metrics.request_count}
├─ Successful:                {metrics.request_count - metrics.error_count}
├─ Errors:                    {metrics.error_count}
└─ Avg Response Time:         {metrics.get_average_response_time():.2f}ms

🧠 ML BACKEND
├─ Total Calls:               {metrics.ml_calls}
├─ Successful:                {metrics.ml_calls - metrics.ml_errors}
├─ Errors:                    {metrics.ml_errors}
├─ Error Rate:                {metrics.get_ml_error_rate():.2f}%
└─ Avg Response Time:         {metrics.get_average_ml_response_time():.2f}ms

🔗 WEBSOCKET
├─ Active Connections:        {metrics.websocket_connections}
└─ Messages Sent:             {metrics.websocket_messages_sent}

🔍 DEDUPLICATION
├─ Checks Performed:          {metrics.duplicate_checks}
├─ Duplicates Found:          {metrics.duplicates_found}
└─ Detection Rate:            {(metrics.duplicates_found/metrics.duplicate_checks*100) if metrics.duplicate_checks > 0 else 0:.2f}%

╔════════════════════════════════════════════════════════════════╗
║ Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                           ║
╚════════════════════════════════════════════════════════════════╝
"""
        return dashboard


# Global metrics instance
_metrics_collector = MetricsCollector()


def get_metrics() -> MetricsCollector:
    """Get global metrics collector instance"""
    return _metrics_collector


def record_request_metric(method: str, endpoint: str, duration_ms: float, status_code: int = 200) -> None:
    """Helper function to record request metric"""
    _metrics_collector.record_request(method, endpoint, duration_ms, status_code)


def record_ml_metric(duration_ms: float, success: bool = True) -> None:
    """Helper function to record ML metric"""
    _metrics_collector.record_ml_call(duration_ms, success)


if __name__ == "__main__":
    # Demo metrics
    metrics = MetricsCollector()
    
    # Simulate some activity
    for i in range(10):
        metrics.record_incident_created("FIRE" if i % 3 == 0 else "MEDICAL", "PENDING")
        metrics.record_report("text" if i % 2 == 0 else "voice")
        metrics.record_request("POST", "/api/user/report", 50 + i * 10, 201)
        metrics.record_ml_call(100 + i * 5)
        metrics.record_websocket_connection("/user")
        metrics.record_websocket_message()
    
    metrics.incidents_by_status["IN_PROGRESS"] = 3
    metrics.incidents_by_status["RESOLVED"] = 2
    
    # Print dashboard
    print(MetricsDashboard.format_dashboard(metrics))
    
    # Print Prometheus format
    print("\n" + "=" * 60)
    print("PROMETHEUS FORMAT")
    print("=" * 60)
    print(PrometheusMetricsFormatter.format_metrics(metrics))
