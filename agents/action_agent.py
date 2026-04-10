class ActionAgent:
    def recommend(self, alerts):
        """
        Suggest specific actions and spare parts based on alerts.
        """
        parts = []
        actions = []
        downtime_est = "0 hours"
        
        for alert in alerts:
            if "Temperature" in alert:
                parts.append("Coolant Pump (CP-02)")
                actions.append("Inspect cooling fins and replace pump lubricant.")
                downtime_est = "2-4 hours"
            if "Vibration" in alert:
                parts.append("Main Bearing (MB-99)")
                actions.append("Perform alignment check and tighten structural bolts.")
                downtime_est = "6-8 hours"
            if "Pressure" in alert:
                parts.append("Seal Kit (SK-401)")
                actions.append("Depressurize and replace worn hydraulic seals.")
                downtime_est = "3 hours"
                
        if not parts:
            parts = ["Standard Filter Kit"]
            actions = ["Routine sensor calibration and cleaning."]
            
        return {
            'parts': list(set(parts)),
            'actions': actions,
            'downtime': downtime_est,
            'log': f"Action Agent: Resource allocation complete. Estimated downtime: {downtime_est}."
        }
