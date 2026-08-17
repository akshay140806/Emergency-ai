import pickle
import os
import re
from datetime import datetime
from fuzzywuzzy import fuzz
from collections import defaultdict
import json

script_dir = os.path.dirname(os.path.abspath(__file__))

# Load ML model
model = pickle.load(open(os.path.join(script_dir, "model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer.pkl"), "rb"))

def preprocess(text):
    return re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', str(text).lower())

class EmergencyReport:
    def __init__(self, source_type, content, timestamp=None, metadata=None):
        self.source_type = source_type  # 'voice', 'text', 'image'
        self.content = content
        self.timestamp = timestamp or datetime.now()
        self.metadata = metadata or {}
        self.processed = False
        
        # Extracted information
        self.incident_type = None
        self.location = None
        self.affected_count = 0
        self.severity_score = 0
        self.keywords = []

class IncidentExtractor:
    """Extract structured information from emergency reports"""
    
    def __init__(self):
        self.location_patterns = [
            r'\b(near|at|in|on)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'\b([A-Z][a-z]+\s+(?:nagar|street|road|avenue|signal|junction))',
            r'\b(anna nagar|t nagar|velachery|adyar|tambaram|guindy|porur)',
        ]
        
        self.count_patterns = [
            r'(\d+)\s+(?:people|persons|injured|dead|trapped|affected)',
            r'(\d+)\s+(?:casualties|victims)',
        ]
        
        self.severity_keywords = {
            'critical': ['dead', 'dying', 'explosion', 'collapsed', 'trapped', 'not breathing'],
            'high': ['fire', 'accident', 'bleeding', 'unconscious', 'attack', 'shooting'],
            'medium': ['injured', 'smoke', 'robbery', 'theft', 'fight'],
            'low': ['minor', 'small', 'help needed']
        }
    
    def extract_location(self, text):
        """Extract location from text"""
        text_lower = text.lower()
        
        # Check predefined locations
        locations = ['anna nagar', 't nagar', 'velachery', 'adyar', 'tambaram', 
                     'guindy', 'porur', 'mylapore', 'chrompet']
        
        for loc in locations:
            if loc in text_lower:
                return loc.title()
        
        # Pattern matching
        for pattern in self.location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        
        return "Unknown"
    
    def extract_affected_count(self, text):
        """Extract number of affected people"""
        for pattern in self.count_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        # Check for keywords without numbers
        if any(word in text.lower() for word in ['injured', 'dead', 'trapped']):
            return 1  # At least 1 person
        
        return 0
    
    def calculate_severity(self, incident_type, affected_count, keywords):
        """Calculate severity score (0-100)"""
        score = 0
        
        # Base score from incident type
        type_scores = {
            'fire': 70,
            'medical': 60,
            'police': 50,
            'distress': 40
        }
        score += type_scores.get(incident_type, 30)
        
        # Add score based on affected count
        score += min(affected_count * 5, 20)
        
        # Add score based on keywords
        text_lower = ' '.join(keywords).lower()
        
        for severity, words in self.severity_keywords.items():
            if any(word in text_lower for word in words):
                if severity == 'critical':
                    score += 20
                elif severity == 'high':
                    score += 10
                elif severity == 'medium':
                    score += 5
                break
        
        return min(score, 100)
    
    def extract_keywords(self, text):
        """Extract important keywords"""
        important_words = [
            'fire', 'accident', 'bleeding', 'unconscious', 'attack', 'robbery',
            'explosion', 'collapsed', 'trapped', 'dead', 'injured', 'smoke',
            'burning', 'crash', 'collision', 'shooting', 'stabbing'
        ]
        
        text_lower = text.lower()
        found_keywords = [word for word in important_words if word in text_lower]
        
        return found_keywords
    
    def process_report(self, report):
        """Process a single report and extract information"""
        text = report.content
        
        # Classify incident type using ML
        processed_text = preprocess(text)
        vec = vectorizer.transform([processed_text])
        probs = model.predict_proba(vec)[0]
        report.incident_type = model.classes_[probs.argmax()]
        
        # Extract location
        report.location = self.extract_location(text)
        
        # Extract affected count
        report.affected_count = self.extract_affected_count(text)
        
        # Extract keywords
        report.keywords = self.extract_keywords(text)
        
        # Calculate severity
        report.severity_score = self.calculate_severity(
            report.incident_type,
            report.affected_count,
            report.keywords
        )
        
        report.processed = True
        
        return report

class IncidentDeduplicator:
    """Deduplicate similar incident reports"""
    
    def __init__(self, similarity_threshold=70):
        self.similarity_threshold = similarity_threshold
    
    def calculate_similarity(self, report1, report2):
        """Calculate similarity between two reports (0-100)"""
        scores = []
        
        # Text similarity
        text_sim = fuzz.token_set_ratio(report1.content.lower(), report2.content.lower())
        scores.append(text_sim * 0.4)  # 40% weight
        
        # Location similarity
        if report1.location != "Unknown" and report2.location != "Unknown":
            loc_sim = fuzz.ratio(report1.location.lower(), report2.location.lower())
            scores.append(loc_sim * 0.3)  # 30% weight
        
        # Incident type match
        if report1.incident_type == report2.incident_type:
            scores.append(30)  # 30% weight
        
        # Time proximity (within 10 minutes = similar)
        time_diff = abs((report1.timestamp - report2.timestamp).total_seconds())
        if time_diff < 600:  # 10 minutes
            time_score = (1 - time_diff / 600) * 20
            scores.append(time_score)
        
        return sum(scores)
    
    def deduplicate(self, reports):
        """Group similar reports into incidents"""
        if not reports:
            return []
        
        incidents = []
        used_indices = set()
        
        for i, report1 in enumerate(reports):
            if i in used_indices:
                continue
            
            # Start new incident with this report
            incident_reports = [report1]
            used_indices.add(i)
            
            # Find similar reports
            for j, report2 in enumerate(reports[i+1:], start=i+1):
                if j in used_indices:
                    continue
                
                similarity = self.calculate_similarity(report1, report2)
                
                if similarity >= self.similarity_threshold:
                    incident_reports.append(report2)
                    used_indices.add(j)
            
            incidents.append(incident_reports)
        
        return incidents

class FusedIncident:
    """Merged incident from multiple reports"""
    
    def __init__(self, reports):
        self.reports = reports
        self.incident_id = datetime.now().strftime("%Y%m%d%H%M%S%f")[:14]
        self.timestamp = min(r.timestamp for r in reports)
        
        # Fuse information from all reports
        self.incident_type = self._fuse_incident_type()
        self.location = self._fuse_location()
        self.affected_count = self._fuse_affected_count()
        self.severity_score = self._fuse_severity()
        self.keywords = self._fuse_keywords()
        self.source_count = len(reports)
        self.sources = [r.source_type for r in reports]
        
        # Priority level
        self.priority = self._calculate_priority()
    
    def _fuse_incident_type(self):
        """Choose most common incident type"""
        types = [r.incident_type for r in self.reports]
        return max(set(types), key=types.count)
    
    def _fuse_location(self):
        """Choose most specific location"""
        locations = [r.location for r in self.reports if r.location != "Unknown"]
        if not locations:
            return "Unknown"
        
        # Return longest (most specific) location
        return max(locations, key=len)
    
    def _fuse_affected_count(self):
        """Take maximum affected count"""
        return max(r.affected_count for r in self.reports)
    
    def _fuse_severity(self):
        """Take maximum severity score"""
        return max(r.severity_score for r in self.reports)
    
    def _fuse_keywords(self):
        """Combine unique keywords"""
        all_keywords = []
        for r in self.reports:
            all_keywords.extend(r.keywords)
        return list(set(all_keywords))
    
    def _calculate_priority(self):
        """Calculate priority level"""
        if self.severity_score >= 80:
            return "CRITICAL"
        elif self.severity_score >= 60:
            return "HIGH"
        elif self.severity_score >= 40:
            return "MEDIUM"
        else:
            return "LOW"
    
    def to_dict(self):
        """Convert to dictionary for display"""
        return {
            "incident_id": self.incident_id,
            "timestamp": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "incident_type": self.incident_type.upper(),
            "location": self.location,
            "affected_count": self.affected_count,
            "severity_score": self.severity_score,
            "priority": self.priority,
            "keywords": self.keywords,
            "source_count": self.source_count,
            "sources": self.sources
        }

class EmergencyFusionSystem:
    """Main fusion system"""
    
    def __init__(self):
        self.extractor = IncidentExtractor()
        self.deduplicator = IncidentDeduplicator(similarity_threshold=70)
        self.incidents = []
    
    def ingest_report(self, source_type, content, metadata=None):
        """Ingest a new emergency report"""
        report = EmergencyReport(source_type, content, metadata=metadata)
        
        # Extract information
        report = self.extractor.process_report(report)
        
        return report
    
    def process_batch(self, reports):
        """Process multiple reports and create fused incidents"""
        # Process all reports
        processed_reports = []
        for report in reports:
            if not report.processed:
                report = self.extractor.process_report(report)
            processed_reports.append(report)
        
        # Deduplicate
        incident_groups = self.deduplicator.deduplicate(processed_reports)
        
        # Create fused incidents
        fused_incidents = []
        for group in incident_groups:
            fused = FusedIncident(group)
            fused_incidents.append(fused)
        
        # Sort by priority and severity
        fused_incidents.sort(key=lambda x: (
            {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}[x.priority],
            x.severity_score
        ), reverse=True)
        
        self.incidents = fused_incidents
        
        return fused_incidents
    
    def display_incidents(self):
        """Display structured incident list"""
        if not self.incidents:
            print("No incidents to display")
            return
        
        print("\n" + "="*80)
        print("EMERGENCY INTELLIGENCE FUSION SYSTEM - INCIDENT DASHBOARD")
        print("="*80)
        print(f"Total Incidents: {len(self.incidents)}")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        for i, incident in enumerate(self.incidents, 1):
            print(f"\n[{i}] INCIDENT #{incident.incident_id}")
            print(f"    Priority: {incident.priority} | Severity: {incident.severity_score}/100")
            print(f"    Type: {incident.incident_type.upper()}")
            print(f"    Location: {incident.location}")
            print(f"    Affected: {incident.affected_count} person(s)")
            print(f"    Keywords: {', '.join(incident.keywords) if incident.keywords else 'None'}")
            print(f"    Sources: {incident.source_count} report(s) ({', '.join(set(incident.sources))})")
            print(f"    Time: {incident.timestamp.strftime('%H:%M:%S')}")
            print("    " + "-"*76)
        
        print("\n" + "="*80)
    
    def export_json(self, filename="incidents.json"):
        """Export incidents to JSON"""
        data = {
            "generated_at": datetime.now().isoformat(),
            "total_incidents": len(self.incidents),
            "incidents": [inc.to_dict() for inc in self.incidents]
        }
        
        filepath = os.path.join(script_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return filepath

if __name__ == "__main__":
    # Example usage
    system = EmergencyFusionSystem()
    
    # Create sample reports
    reports = [
        EmergencyReport('text', 'Accident near Anna Nagar, 2 injured'),
        EmergencyReport('voice', 'Bike crash Anna Nagar signal'),
        EmergencyReport('text', 'Vehicle accident at Anna Nagar junction, people hurt'),
        EmergencyReport('text', 'Fire in T Nagar building'),
        EmergencyReport('voice', 'Major fire T Nagar, smoke everywhere'),
    ]
    
    # Process
    incidents = system.process_batch(reports)
    
    # Display
    system.display_incidents()
    
    # Export
    filepath = system.export_json()
    print(f"\nExported to: {filepath}")
