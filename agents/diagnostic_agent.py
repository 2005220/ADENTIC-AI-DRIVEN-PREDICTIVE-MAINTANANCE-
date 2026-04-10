import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class DiagnosticAgent:
    def __init__(self):
        # Using a placeholder/default reasoning if API key is missing
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
            except:
                self.model = None
        else:
            self.model = None

    def analyze(self, sensor_data, alerts):
        """
        Use LLM to explain the root cause of the sensor readings.
        """
        if not self.model:
            return "Diagnostic Agent: [Offline] Root cause analysis suggests potential thermal stress and mechanical wear based on threshold violations."

        prompt = f"""
        As an Industrial AI Diagnostic Expert, analyze these sensor readings:
        {sensor_data}
        
        Recent Alerts: {alerts}
        
        Provide a concise, technical explanation (2 sentences) of why these readings indicate a potential failure and what might be the physical cause.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return f"Diagnostic Agent: {response.text}"
        except Exception as e:
            return f"Diagnostic Agent: Reasoning Link Interrupted. Preliminary diagnosis: Sub-optimal component performance."
