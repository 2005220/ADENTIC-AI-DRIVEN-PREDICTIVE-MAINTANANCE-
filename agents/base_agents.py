import json
import os

class BaseAgent:
    def __init__(self, name, description):
        self.name = name
        self.description = description

    def log(self, message):
        print(f"[{self.name}] {message}")

class MonitoringAgent(BaseAgent):
    def __init__(self):
        super().__init__("Monitoring Agent", "Monitors sensor data and ML predictions for anomalies.")

    def analyze(self, sensor_data, failure_prob):
        self.log(f"Analyzing sensor data: Temp={sensor_data['temperature']:.2f}, Vib={sensor_data['vibration']:.2f}")
        trigger = False
        reason = ""
        
        if failure_prob > 0.7:
            trigger = True
            reason = f"High failure probability detected: {failure_prob:.2%}"
        elif sensor_data['temperature'] > 85:
            trigger = True
            reason = "Critical temperature threshold exceeded (>85°C)"
        
        return trigger, reason

class DiagnosticAgent(BaseAgent):
    def __init__(self):
        super().__init__("Diagnostic Agent", "Diagnoses the root cause of potential failures using simulated LLM reasoning.")

    def diagnose(self, sensor_data, reason):
        self.log("Running diagnostic reasoning...")
        # Simulated LLM Reasoning
        diagnosis = f"Root Cause Analysis: {reason}. "
        if sensor_data['temperature'] > 85:
            diagnosis += "Excessive heat suggests a cooling system failure or friction in bearings. "
        if sensor_data['vibration'] > 0.7:
            diagnosis += "High vibration indicates possible misalignment or mechanical imbalance. "
        
        diagnosis += "The combination of these factors points to a high risk of catastrophic failure if not addressed."
        return diagnosis

class PlanningAgent(BaseAgent):
    def __init__(self):
        super().__init__("Planning Agent", "Generates a maintenance schedule and technical steps.")

    def create_plan(self, diagnosis):
        self.log("Generating maintenance plan...")
        plan = [
            "CRITICAL: Immediate component isolation recommended.",
            "STEP 1: Schedule technician for bearing assembly inspection.",
            "STEP 2: Provision vibration damping kit VDK-09.",
            "STEP 3: Execute lubricant flush and replacement within 24 operational hours."
        ]
        return " | ".join(plan)

class ActionAgent(BaseAgent):
    def __init__(self):
        super().__init__("Action Recommendation Agent", "Suggests specific tools and spare parts.")

    def recommend_actions(self):
        self.log("Recommending tools and parts...")
        parts = ["Thermal Paste", "Bearing Kit XJ-200", "Synthetic Lubricant"]
        tools = ["Infrared Thermometer", "Vibration Analyzer", "Torque Wrench"]
        return f"PREPARE ASSETS: [Parts: {', '.join(parts)}] | [Tools: {', '.join(tools)}]"

class CommunicationAgent(BaseAgent):
    def __init__(self):
        super().__init__("Communication Agent", "Sends alerts and summaries to the operations team.")

    def notify(self, summary):
        self.log(f"NOTIFYING TEAM: {summary['alert_level']} Alert! - {summary['short_summary']}")
        return f"Alert sent to Maintenance Supervisor: {summary['short_summary']}"
