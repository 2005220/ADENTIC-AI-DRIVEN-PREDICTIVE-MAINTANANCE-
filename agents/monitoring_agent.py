class MonitoringAgent:
    def __init__(self, thresholds=None):
        self.thresholds = thresholds or {
            'temperature': 85.0,
            'vibration': 0.8,
            'pressure': 130.0
        }

    def evaluate(self, sensor_data):
        """
        Check if any sensor exceeds safety thresholds.
        """
        alerts = []
        if sensor_data['temperature'] > self.thresholds['temperature']:
            alerts.append(f"Critical Temperature: {sensor_data['temperature']:.2f}°C")
        if sensor_data['vibration'] > self.thresholds['vibration']:
            alerts.append(f"Abnormal Vibration: {sensor_data['vibration']:.2f}G")
        if sensor_data['pressure'] > self.thresholds['pressure']:
            alerts.append(f"High Pressure: {sensor_data['pressure']:.2f}psi")
            
        is_triggered = len(alerts) > 0
        return {
            'triggered': is_triggered,
            'alerts': alerts,
            'log': f"Monitoring Agent: {'Anomaly detected!' if is_triggered else 'All systems vertical.'}"
        }
