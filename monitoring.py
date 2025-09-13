"""
Production Monitoring for PDF Extraction Service
Tracks performance, usage, and system health
"""

import time
import psutil
import GPUtil
from functools import wraps
import json
import logging
from datetime import datetime

class ProductionMonitor:
    """Monitor system performance and usage metrics"""
    
    def __init__(self):
        self.metrics = {
            'total_documents_processed': 0,
            'total_processing_time': 0,
            'average_processing_time': 0,
            'success_rate': 0,
            'gpu_utilization': [],
            'memory_usage': [],
            'errors': []
        }
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('production.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def track_processing_time(self, func):
        """Decorator to track processing time"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                success = True
                error = None
            except Exception as e:
                success = False
                error = str(e)
                self.logger.error(f"Processing error: {e}")
                raise
            finally:
                end_time = time.time()
                processing_time = end_time - start_time
                
                # Update metrics
                self.metrics['total_documents_processed'] += 1
                self.metrics['total_processing_time'] += processing_time
                self.metrics['average_processing_time'] = (
                    self.metrics['total_processing_time'] / 
                    self.metrics['total_documents_processed']
                )
                
                # Log processing details
                self.logger.info(f"""
                Document processed:
                - Success: {success}
                - Processing time: {processing_time:.2f}s
                - Total processed: {self.metrics['total_documents_processed']}
                - Average time: {self.metrics['average_processing_time']:.2f}s
                """)
                
                if not success:
                    self.metrics['errors'].append({
                        'timestamp': datetime.now().isoformat(),
                        'error': error,
                        'processing_time': processing_time
                    })
            
            return result
        return wrapper
    
    def get_system_metrics(self):
        """Get current system performance metrics"""
        # CPU and Memory
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        # GPU metrics (if available)
        gpu_metrics = []
        try:
            gpus = GPUtil.getGPUs()
            for gpu in gpus:
                gpu_metrics.append({
                    'id': gpu.id,
                    'name': gpu.name,
                    'utilization': gpu.load * 100,
                    'memory_used': gpu.memoryUsed,
                    'memory_total': gpu.memoryTotal,
                    'temperature': gpu.temperature
                })
        except:
            gpu_metrics = [{'error': 'GPU metrics unavailable'}]
        
        return {
            'timestamp': datetime.now().isoformat(),
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'memory_available_gb': memory.available / (1024**3),
            'gpu_metrics': gpu_metrics
        }
    
    def get_business_metrics(self):
        """Get business-relevant metrics"""
        total_docs = self.metrics['total_documents_processed']
        total_errors = len(self.metrics['errors'])
        
        success_rate = ((total_docs - total_errors) / total_docs * 100) if total_docs > 0 else 0
        
        return {
            'total_documents_processed': total_docs,
            'success_rate': f"{success_rate:.2f}%",
            'average_processing_time': f"{self.metrics['average_processing_time']:.2f}s",
            'total_errors': total_errors,
            'uptime_hours': time.time() / 3600  # Simplified uptime
        }
    
    def save_metrics(self, filename='metrics.json'):
        """Save metrics to file"""
        all_metrics = {
            'system': self.get_system_metrics(),
            'business': self.get_business_metrics(),
            'detailed': self.metrics
        }
        
        with open(filename, 'w') as f:
            json.dump(all_metrics, f, indent=2)
        
        return all_metrics

# Global monitor instance
monitor = ProductionMonitor()

