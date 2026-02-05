"""
Report Generator - Componente No Crítico
Genera reportes post-sesión con análisis detallado
"""

import sqlite3
import json
from datetime import datetime
from config import DB_PATH

class ReportGenerator:
    """Generador de reportes post-sesión"""
    
    def __init__(self):
        self.db_path = DB_PATH
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos SQLite"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de sesiones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TIMESTAMP,
                end_time TIMESTAMP,
                duration_seconds REAL,
                total_packets INTEGER,
                total_alerts INTEGER
            )
        ''')
        
        # Tabla de alertas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                type TEXT,
                priority INTEGER,
                message TEXT,
                timestamp REAL,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        ''')
        
        # Tabla de telemetría (muestras)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS telemetry_samples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                timestamp REAL,
                rpm INTEGER,
                speed_kmh REAL,
                gear INTEGER,
                engine_temp REAL,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_session(self, start_time, end_time, total_packets, alerts):
        """Guarda una sesión en la base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        duration = (end_time - start_time).total_seconds()
        
        # Insertar sesión
        cursor.execute('''
            INSERT INTO sessions (start_time, end_time, duration_seconds, total_packets, total_alerts)
            VALUES (?, ?, ?, ?, ?)
        ''', (start_time, end_time, duration, total_packets, len(alerts)))
        
        session_id = cursor.lastrowid
        
        # Insertar alertas
        for alert in alerts:
            cursor.execute('''
                INSERT INTO alerts (session_id, type, priority, message, timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (session_id, alert.get('type'), alert.get('priority'), 
                  alert.get('message'), alert.get('timestamp')))
        
        conn.commit()
        conn.close()
        
        return session_id
    
    def generate_report(self, session_id=None):
        """Genera un reporte detallado de una sesión"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if session_id is None:
            # Obtener la última sesión
            cursor.execute('SELECT MAX(id) FROM sessions')
            session_id = cursor.fetchone()[0]
        
        if session_id is None:
            return {"error": "No hay sesiones disponibles"}
        
        # Obtener datos de la sesión
        cursor.execute('''
            SELECT start_time, end_time, duration_seconds, total_packets, total_alerts
            FROM sessions WHERE id = ?
        ''', (session_id,))
        
        session_data = cursor.fetchone()
        if not session_data:
            return {"error": "Sesión no encontrada"}
        
        start_time, end_time, duration, total_packets, total_alerts = session_data
        
        # Obtener alertas por tipo
        cursor.execute('''
            SELECT type, priority, COUNT(*) as count
            FROM alerts
            WHERE session_id = ?
            GROUP BY type, priority
            ORDER BY priority, type
        ''', (session_id,))
        
        alerts_by_type = {}
        for row in cursor.fetchall():
            alert_type, priority, count = row
            key = f"{alert_type}_P{priority}"
            alerts_by_type[key] = count
        
        # Obtener estadísticas de telemetría
        cursor.execute('''
            SELECT 
                AVG(rpm) as avg_rpm,
                MAX(rpm) as max_rpm,
                AVG(speed_kmh) as avg_speed,
                MAX(speed_kmh) as max_speed,
                AVG(engine_temp) as avg_temp,
                MAX(engine_temp) as max_temp
            FROM telemetry_samples
            WHERE session_id = ?
        ''', (session_id,))
        
        stats = cursor.fetchone()
        
        conn.close()
        
        # Generar reporte
        report = {
            "session_id": session_id,
            "start_time": start_time,
            "end_time": end_time,
            "duration_seconds": duration,
            "duration_formatted": f"{int(duration // 60)}m {int(duration % 60)}s",
            "total_packets": total_packets,
            "total_alerts": total_alerts,
            "alerts_by_type": alerts_by_type,
            "statistics": {
                "avg_rpm": round(stats[0] or 0, 2),
                "max_rpm": stats[1] or 0,
                "avg_speed_kmh": round(stats[2] or 0, 2),
                "max_speed_kmh": round(stats[3] or 0, 2),
                "avg_engine_temp": round(stats[4] or 0, 2),
                "max_engine_temp": round(stats[5] or 0, 2)
            },
            "recommendations": self._generate_recommendations(alerts_by_type, stats)
        }
        
        return report
    
    def _generate_recommendations(self, alerts_by_type, stats):
        """Genera recomendaciones basadas en los datos"""
        recommendations = []
        
        # Recomendaciones basadas en alertas
        if alerts_by_type.get('P1_P1', 0) > 10:
            recommendations.append({
                "type": "critical",
                "message": "Se detectaron múltiples alertas críticas. Revisa la configuración del vehículo y tu estilo de conducción."
            })
        
        if alerts_by_type.get('P2_P2', 0) > 20:
            recommendations.append({
                "type": "warning",
                "message": "Considera mejorar la técnica de frenado y aceleración para reducir el desgaste."
            })
        
        # Recomendaciones basadas en estadísticas
        if stats and stats[5] and stats[5] > 110:
            recommendations.append({
                "type": "info",
                "message": "La temperatura del motor alcanzó valores altos. Considera ajustar la configuración de refrigeración."
            })
        
        if stats and stats[1] and stats[1] > 11000:
            recommendations.append({
                "type": "warning",
                "message": "RPM máximas muy altas detectadas. Cambia de marcha antes para proteger el motor."
            })
        
        if not recommendations:
            recommendations.append({
                "type": "success",
                "message": "¡Buen trabajo! No se detectaron problemas significativos en esta sesión."
            })
        
        return recommendations
    
    def save_report_to_file(self, session_id=None, filename=None):
        """Guarda el reporte en un archivo JSON"""
        report = self.generate_report(session_id)
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
        
        return filename
