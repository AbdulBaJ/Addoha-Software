import socket
import time
import threading

class TcpPrinter:
    def __init__(self, host='192.168.1.100', port=9100, simulate=False):
        self.host = host
        self.port = port
        self.simulate = simulate
        self._lock = threading.Lock()

    def set_simulate(self, simulate):
        self.simulate = simulate

    def get_status(self):
        if self.simulate:
            return "Ready (Simulated)"
        
        # Simple check: try to connect
        try:
            with socket.create_connection((self.host, self.port), timeout=2):
                return "Ready"
        except (socket.timeout, ConnectionRefusedError, OSError):
            return "Offline"

    def print_label(self, zpl_data):
        """
        Sends ZPL (or other data) to the printer.
        """
        if self.simulate:
            print(f"[SIMULATION] Printing to {self.host}:{self.port}:\n{zpl_data}")
            time.sleep(1) # Simulate delay
            return True, "Printed (Simulated)"

        try:
            with self._lock:
                with socket.create_connection((self.host, self.port), timeout=5) as sock:
                    sock.sendall(zpl_data.encode('utf-8'))
            return True, "Printed successfully"
        except Exception as e:
            return False, str(e)

# Global instance (configure as needed)
printer = TcpPrinter(simulate=True) # Default to simulate for safety
