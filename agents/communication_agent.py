class CommunicationAgent:
    def format_output(self, summary_data):
        """
        Convert complex AI logs into a simplified technician alert.
        """
        tech_status = "STABLE" if not summary_data['alerts'] else "ACTION_REQUIRED"
        
        report_text = f"""
========================================
INDUSTRIAL AI PROTOCOL REPORT
========================================
STATUS: {tech_status}
PRIORITY: {summary_data.get('priority', 'N/A')}
----------------------------------------
DIAGNOSIS:
{summary_data.get('diagnosis', 'No issues detected during monitoring.')}

RECOMMENDED ACTIONS:
{chr(10).join(['- ' + a for a in summary_data.get('actions', [])])}

SPARE PARTS:
{', '.join(summary_data.get('parts', []))}

ESTIMATED DOWNTIME: {summary_data.get('downtime', '0 hrs')}
========================================
        """
        
        return {
            'tech_alert': f"Uplink Alert [{tech_status}]: {summary_data['log_digest']}",
            'report_content': report_text,
            'log': "Communication Agent: Report synthesized for technical downlink."
        }
