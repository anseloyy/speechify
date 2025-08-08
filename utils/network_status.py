import socket
import logging
import threading
import time
from config import NETWORK_CHECK_INTERVAL

logger = logging.getLogger(__name__)

class NetworkStatus:
    def __init__(self, check_interval=None):
        """
        Initialize the network status checker
        
        Args:
            check_interval: How often to check network status (in seconds)
                           If None, uses NETWORK_CHECK_INTERVAL from config
        """
        self.online = False
        self.check_interval = check_interval if check_interval is not None else NETWORK_CHECK_INTERVAL
        self.update_thread = None
        self.stop_event = threading.Event()
        
        # Check status immediately
        self.check_connection()
        
        # Start periodic checking
        self._start_checking()
    
    def _start_checking(self):
        """Start checking network status in a background thread"""
        if self.update_thread is None or not self.update_thread.is_alive():
            self.stop_event.clear()
            self.update_thread = threading.Thread(target=self._check_loop)
            self.update_thread.daemon = True
            self.update_thread.start()
            logger.info("Network status monitoring started")
    
    def _check_loop(self):
        """Continuously check network status at specified intervals"""
        while not self.stop_event.is_set():
            self.check_connection()
            time.sleep(self.check_interval)
    
    def check_connection(self):
        """Check if the device is connected to the internet"""
        previous_status = self.online
        
        try:
            # Try to connect to Google's DNS server
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            self.online = True
        except OSError:
            self.online = False
        
        # Log status changes
        if previous_status != self.online:
            status_str = "online" if self.online else "offline"
            logger.info(f"Network status changed to: {status_str}")
        
        return self.online
    
    def is_online(self):
        """Get the current network status"""
        return self.online
    
    def stop(self):
        """Stop the network checking thread"""
        if self.update_thread and self.update_thread.is_alive():
            self.stop_event.set()
            self.update_thread.join(timeout=1.0)
            logger.info("Network status monitoring stopped")
