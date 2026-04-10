import os
import json
import joblib
import pandas as pd
from datetime import datetime

# Import agents
from agents.monitoring_agent import MonitoringAgent
from agents.diagnostic_agent import DiagnosticAgent
from agents.planning_agent import PlanningAgent
from agents.action_agent import ActionAgent
from agents.communication_agent import CommunicationAgent

class SystemController:
    def __init__(self):
        self.memory_path = 'memory/maintenance_history.json'
        os.makedirs('memory', exist_ok=True)
        
        # Load Models
        try:
            self.failure_model = joblib.load('ml_model/failure_model.pkl')
            self.rul_model = joblib.load('ml_model/rul_model.pkl')
        except:
            self.failure_model = None
            self.rul_model = None
            
        # Initialize Agents
        self.monitoring = MonitoringAgent()
        self.diagnostic = DiagnosticAgent()
        self.planning = PlanningAgent()
        self.action = ActionAgent()
        self.communication = CommunicationAgent()

    def run_prediction_pipeline(self, sensor_data):
        """
        Input: sensor_data dict
        Output: Full agentic response package
        """
        df = pd.DataFrame([sensor_data])
        
        # 1. ML Predictions
        fail_prob = self.failure_model.predict_proba(df)[0][1] if self.failure_model else 0.05
        rul = self.rul_model.predict(df)[0] if self.rul_model else 4500.0
        health_score = max(0, 100 - (fail_prob * 100))
        
        # 2. Agent Workflow
        agent_logs = []
        
        # Monitoring
        m_result = self.monitoring.evaluate(sensor_data)
        agent_logs.append({'agent': 'Monitoring', 'output': m_result['log']})
        
        # Diagnostic (Always run if failure prob is high enough OR if triggered)
        diagnosis = "Nominal operations detected."
        alerts = m_result['alerts']
        if fail_prob > 0.4 or m_result['triggered']:
            diagnosis = self.diagnostic.analyze(sensor_data, alerts)
            agent_logs.append({'agent': 'Diagnostic', 'output': diagnosis})
        
        # Planning
        p_result = self.planning.plan(fail_prob, health_score)
        agent_logs.append({'agent': 'Planning', 'output': p_result['log']})
        
        # Action
        a_result = self.action.recommend(alerts if alerts else ["Routine Check"])
        agent_logs.append({'agent': 'Action', 'output': a_result['log']})
        
        # Communication
        log_digest = f"System at {health_score:.1f}% Health. Remaining useful life: {rul:.0f} hrs."
        summary_payload = {
            'alerts': alerts,
            'log_digest': log_digest,
            'diagnosis': diagnosis,
            'actions': a_result['actions'],
            'parts': a_result['parts'],
            'downtime': a_result['downtime'],
            'priority': p_result['priority']
        }
        c_result = self.communication.format_output(summary_payload)
        agent_logs.append({'agent': 'Communication', 'output': c_result['log']})
        
        # 3. Final Result Package
        result = {
            'id': int(datetime.now().timestamp()),
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'sensor_data': sensor_data,
            'predictions': {
                'failure_probability': float(fail_prob),
                'health_score': float(health_score),
                'remaining_useful_life': float(rul)
            },
            'maintenance_plan': {
                'priority': p_result['priority'],
                'schedule': p_result['schedule'],
                'actions': a_result['actions'],
                'spare_parts': a_result['parts'],
                'downtime_est': a_result['downtime']
            },
            'diagnostic_explanation': diagnosis,
            'tech_alert': c_result['tech_alert'],
            'report_content': c_result['report_content'],
            'agent_steps': agent_logs
        }
        
        # 4. Memory Persistence
        self.save_to_memory(result)
        
        return result

    def save_to_memory(self, record):
        history = []
        if os.path.exists(self.memory_path):
            with open(self.memory_path, 'r') as f:
                try:
                    history = json.load(f)
                except:
                    history = []
        
        history.append(record)
        # Keep last 100 records
        history = history[-100:]
        
        with open(self.memory_path, 'w') as f:
            json.dump(history, f, indent=4)

    def get_history(self):
        if os.path.exists(self.memory_path):
            with open(self.memory_path, 'r') as f:
                return json.load(f)
        return []
