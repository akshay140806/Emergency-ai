"""
Unit Tests for Emergency AI Gateway
Tests core gateway functionality, error handling, and data integrity
"""

import pytest
import json
from unittest.mock import patch, MagicMock
from datetime import datetime

# Import the gateway app
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from integration_gateway.gateway import (
    create_incident_schema,
    calculate_statistics,
    count_by_type,
    count_by_status,
    calculate_average_severity,
    matches_responder_type,
    _probe_component
)


class TestIncidentSchema:
    """Test incident schema creation and validation"""
    
    def test_create_incident_base_schema(self):
        """Test basic incident schema creation"""
        data = {
            "location": "Anna Nagar, Chennai",
            "incident_type": "ACCIDENT",
            "severity_score": 85,
            "confidence": 0.92,
            "description": "Two vehicle collision"
        }
        
        incident = create_incident_schema(data)
        
        # Verify required fields exist
        assert "incident_id" in incident
        assert "timestamp" in incident
        assert incident["location"] == "Anna Nagar, Chennai"
        assert incident["incident_type"] == "ACCIDENT"
        assert incident["status"] == "PENDING"
    
    def test_incident_defaults(self):
        """Test that schema provides sensible defaults"""
        incident = create_incident_schema({})
        
        assert incident["location"] == "Unknown"
        assert incident["incident_type"] == "UNKNOWN"
        assert incident["severity_score"] == 0
        assert incident["status"] == "PENDING"
        assert incident["assigned_responders"] == []
    
    def test_incident_type_preservation(self):
        """Test that incident type is preserved accurately"""
        incident_types = ["MEDICAL", "ACCIDENT", "FIRE", "POLICE", "DISTRESS"]
        
        for inc_type in incident_types:
            incident = create_incident_schema({"incident_type": inc_type})
            assert incident["incident_type"] == inc_type


class TestStatisticsCalculation:
    """Test incident statistics calculations"""
    
    def test_calculate_statistics_empty_list(self):
        """Test statistics with no incidents"""
        stats = calculate_statistics([])
        assert stats == {}
    
    def test_calculate_statistics_status_counts(self):
        """Test status counting in statistics"""
        incidents = [
            {"status": "PENDING", "severity_score": 50},
            {"status": "PENDING", "severity_score": 75},
            {"status": "IN_PROGRESS", "severity_score": 85},
            {"status": "RESOLVED", "severity_score": 40}
        ]
        
        stats = calculate_statistics(incidents)
        
        assert stats["total"] == 4
        assert stats["pending"] == 2
        assert stats["in_progress"] == 1
        assert stats["resolved"] == 1
    
    def test_calculate_average_severity(self):
        """Test average severity calculation"""
        incidents = [
            {"severity_score": 50},
            {"severity_score": 100},
            {"severity_score": 75}
        ]
        
        avg = calculate_average_severity(incidents)
        assert avg == 75.0
    
    def test_calculate_average_severity_empty(self):
        """Test average severity with empty list"""
        avg = calculate_average_severity([])
        assert avg == 0


class TestCountAggregations:
    """Test incident counting and grouping"""
    
    def test_count_by_type(self):
        """Test counting incidents by type"""
        incidents = [
            {"incident_type": "MEDICAL"},
            {"incident_type": "ACCIDENT"},
            {"incident_type": "MEDICAL"},
            {"incident_type": "FIRE"}
        ]
        
        counts = count_by_type(incidents)
        
        assert counts["MEDICAL"] == 2
        assert counts["ACCIDENT"] == 1
        assert counts["FIRE"] == 1
    
    def test_count_by_status(self):
        """Test counting incidents by status"""
        incidents = [
            {"status": "PENDING"},
            {"status": "IN_PROGRESS"},
            {"status": "PENDING"}
        ]
        
        counts = count_by_status(incidents)
        
        assert counts["PENDING"] == 2
        assert counts["IN_PROGRESS"] == 1
    
    def test_count_by_type_with_unknown(self):
        """Test handling of unknown incident types"""
        incidents = [
            {"incident_type": "MEDICAL"},
            {}  # Missing type defaults to UNKNOWN
        ]
        
        counts = count_by_type(incidents)
        assert counts["UNKNOWN"] == 1
        assert counts["MEDICAL"] == 1


class TestResponderMatching:
    """Test responder type matching logic"""
    
    def test_ambulance_matching(self):
        """Test ambulance responder matching"""
        medical_incident = {"incident_type": "MEDICAL"}
        accident_incident = {"incident_type": "ACCIDENT"}
        fire_incident = {"incident_type": "FIRE"}
        
        assert matches_responder_type(medical_incident, "ambulance") is True
        assert matches_responder_type(accident_incident, "ambulance") is True
        assert matches_responder_type(fire_incident, "ambulance") is False
    
    def test_police_matching(self):
        """Test police responder matching"""
        police_incident = {"incident_type": "POLICE"}
        crime_incident = {"incident_type": "CRIME"}
        distress_incident = {"incident_type": "DISTRESS"}
        
        assert matches_responder_type(police_incident, "police") is True
        assert matches_responder_type(crime_incident, "police") is True
        assert matches_responder_type(distress_incident, "police") is True
    
    def test_fire_matching(self):
        """Test fire responder matching"""
        fire_incident = {"incident_type": "FIRE"}
        medical_incident = {"incident_type": "MEDICAL"}
        
        assert matches_responder_type(fire_incident, "fire") is True
        assert matches_responder_type(medical_incident, "fire") is False
    
    def test_unknown_responder_type(self):
        """Test behavior with unknown responder type"""
        incident = {"incident_type": "MEDICAL"}
        result = matches_responder_type(incident, "unknown_type")
        assert result is False


class TestComponentProbing:
    """Test health check and component probing"""
    
    @patch('socket.create_connection')
    def test_probe_component_success(self, mock_socket):
        """Test successful component probe"""
        mock_socket.return_value.__enter__ = MagicMock()
        mock_socket.return_value.__exit__ = MagicMock(return_value=None)
        
        status = _probe_component("http://localhost:5000")
        assert status == "connected"
    
    @patch('socket.create_connection')
    def test_probe_component_failure(self, mock_socket):
        """Test failed component probe"""
        mock_socket.side_effect = Exception("Connection refused")
        
        status = _probe_component("http://localhost:5000")
        assert status == "unreachable"
    
    def test_probe_component_invalid_url(self):
        """Test probing invalid URL"""
        status = _probe_component("invalid://url")
        assert status == "unreachable"


class TestDataIntegrity:
    """Test data integrity and consistency"""
    
    def test_incident_timestamp_is_valid_iso(self):
        """Test that incident timestamps are valid ISO format"""
        incident = create_incident_schema({})
        
        # Should not raise exception
        try:
            datetime.fromisoformat(incident["timestamp"])
        except ValueError:
            pytest.fail("Timestamp is not valid ISO format")
    
    def test_incident_id_uniqueness(self):
        """Test that incident IDs are unique"""
        incident1 = create_incident_schema({})
        incident2 = create_incident_schema({})
        
        assert incident1["incident_id"] != incident2["incident_id"]
    
    def test_incident_status_values(self):
        """Test that incident status is always valid"""
        valid_statuses = ["PENDING", "IN_PROGRESS", "RESOLVED"]
        
        # New incidents should be PENDING
        incident = create_incident_schema({})
        assert incident["status"] in valid_statuses


class TestErrorHandling:
    """Test error handling and edge cases"""
    
    def test_missing_severity_score_defaults_to_zero(self):
        """Test that missing severity score defaults correctly"""
        incident = create_incident_schema({})
        assert incident["severity_score"] == 0
        assert isinstance(incident["severity_score"], (int, float))
    
    def test_negative_severity_score_preserved(self):
        """Test that negative scores are handled"""
        incident = create_incident_schema({"severity_score": -10})
        # Should not error, even if not ideal
        assert "severity_score" in incident
    
    def test_empty_string_location(self):
        """Test handling of empty location string"""
        incident = create_incident_schema({"location": ""})
        # Empty string is acceptable (caller can validate)
        assert incident["location"] == ""
    
    def test_none_values_handled_gracefully(self):
        """Test that None values don't break functions"""
        incidents = [
            {"severity_score": None, "status": "PENDING"},
            {"severity_score": 50, "status": None}
        ]
        
        # Should not raise exception
        stats = calculate_statistics(incidents)
        assert "total" in stats


# Integration test markers
@pytest.mark.integration
class TestGatewayIntegration:
    """Integration tests with actual gateway components"""
    
    def test_incident_flow_stats_calculation(self):
        """Test complete incident flow through statistical functions"""
        # Create test incident
        incident_data = {
            "location": "Test Location",
            "incident_type": "MEDICAL",
            "severity_score": 75,
            "description": "Test incident",
            "reporter_phone": "+91-1234567890"
        }
        
        incident = create_incident_schema(incident_data)
        
        # Simulate incident store
        incidents_list = [incident]
        
        # Calculate statistics
        stats = calculate_statistics(incidents_list)
        types = count_by_type(incidents_list)
        
        # Verify flow
        assert stats["total"] == 1
        assert types["MEDICAL"] == 1
        assert incident["location"] == "Test Location"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
