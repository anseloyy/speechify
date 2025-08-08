import os
import psutil
import logging
import threading
import time
from config import SYSTEM_CHECK_INTERVAL

# Define the monitor interval to match system check interval
MONITOR_INTERVAL = SYSTEM_CHECK_INTERVAL

logger = logging.getLogger(__name__)

class SystemMonitor:
    def __init__(self):
        """Initialize the system monitor to track CPU and memory usage"""
        self.cpu_usage = 0
        self.memory_usage = 0
        self.update_thread = None
        self.stop_event = threading.Event()
        
        # Start monitoring in a background thread
        self._start_monitoring()
    
    def _start_monitoring(self):
        """Start monitoring system resources in a background thread"""
        if self.update_thread is None or not self.update_thread.is_alive():
            self.stop_event.clear()
            self.update_thread = threading.Thread(target=self._monitor_loop)
            self.update_thread.daemon = True
            self.update_thread.start()
            logger.info("System monitoring started")
    
    def _monitor_loop(self):
        """Continuously monitor system resources at specified intervals"""
        while not self.stop_event.is_set():
            try:
                # Get CPU usage
                self.cpu_usage = psutil.cpu_percent(interval=None)
                
                # Get memory usage
                memory = psutil.virtual_memory()
                self.memory_usage = memory.percent
                
                logger.debug(f"System status: CPU {self.cpu_usage}%, Memory {self.memory_usage}%")
            
            except Exception as e:
                logger.error(f"Error monitoring system: {str(e)}")
            
            # Sleep for the specified interval
            time.sleep(SYSTEM_CHECK_INTERVAL)
    
    def stop(self):
        """Stop the monitoring thread"""
        if self.update_thread and self.update_thread.is_alive():
            self.stop_event.set()
            self.update_thread.join(timeout=1.0)
            logger.info("System monitoring stopped")
    
    def get_status(self):
        """Get the current system status"""
        return {
            'cpu': round(self.cpu_usage),
            'memory': round(self.memory_usage)
        }
