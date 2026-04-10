class PlanningAgent:
    def plan(self, failure_prob, health_score):
        """
        Determine maintenance urgency and schedule.
        """
        priority = "Low"
        schedule = "Next 30 Days"
        
        if failure_prob > 0.8:
            priority = "Critical"
            schedule = "Immediate Shutdown Required"
        elif failure_prob > 0.5:
            priority = "High"
            schedule = "Within 48 Hours"
        elif failure_prob > 0.3:
            priority = "Medium"
            schedule = "Next 7 Days"
            
        return {
            'priority': priority,
            'schedule': schedule,
            'log': f"Planning Agent: Maintenance assigned {priority} priority. Action required {schedule}."
        }
