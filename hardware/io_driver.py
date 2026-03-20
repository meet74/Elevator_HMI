# =============================================================
# hardware/io_driver.py
# =============================================================
import threading
import time
from hardware.binary_protocol import encode




class HardwareDriver(threading.Thread):
    def __init__(self, db, sm):
        super().__init__(daemon=True)
        self.db = db
        self.sm = sm
        self.last_rx = time.time()


    def run(self):
        while True:
            self._tx()
            self._rx()
            self._watchdog()
            time.sleep(0.2)


    def _tx(self):
        for cid, ctype, payload in self.db.fetch_new():
        # send encode(...) over UART / TCP here
            self.db.mark_sent(cid)


    def _rx(self):
    # receive controller frame
    # decode state + floor
        pass


    def _watchdog(self):
        if time.time() - self.last_rx > 1.5:
            self.sm.state = self.sm.state.DISCONNECTED