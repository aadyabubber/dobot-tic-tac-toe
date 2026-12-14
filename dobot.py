"""Robot control abstraction (real or dry-run mock)."""
from __future__ import annotations
import time


class DobotController:
    def __init__(self, port=None, dry_run=True):
        self.port = port
        self.dry_run = dry_run
        self.connected = True

    def connect(self):
        if self.dry_run:
            print('[MOCK ROBOT] connect skipped (dry-run)')
        else:
            # Placeholder for real connection
            print(f'[ROBOT] Connecting to {self.port} ...')
        self.connected = True

    def move_to_safe_home(self):
        if not self.connected: return
        if self.dry_run:
            print('[MOCK ROBOT] move_to_safe_home')
        else:
            print('[ROBOT] Moving to home pose')

    def pick_and_lift(self, x, y, z_approach, z_pick, z_lift):
        if self.dry_run:
            print(f'[MOCK ROBOT] pick sequence at ({x},{y}) approach={z_approach} pick={z_pick} lift={z_lift}')
            return
        print(f'[ROBOT] Move above ({x},{y},{z_approach})')
        print(f'[ROBOT] Descend to pick {z_pick}')
        print('[ROBOT] Close gripper')
        print(f'[ROBOT] Lift to {z_lift}')
        time.sleep(0.2)

    def place_and_release(self, x, y, z_place):
        if self.dry_run:
            print(f'[MOCK ROBOT] place ({x},{y},{z_place}) + release')
            return
        print(f'[ROBOT] Move to place ({x},{y},{z_place})')
        print('[ROBOT] Open gripper')
        time.sleep(0.2)

    def disconnect(self):
        if self.connected:
            if self.dry_run:
                print('[MOCK ROBOT] disconnect')
            else:
                print('[ROBOT] Disconnecting')
            self.connected = False

"""dobot.py

Dobot controller wrapper with a Mock implementation for dry runs.

Classes:
- DobotController: wraps pydobot.Dobot calls with safe fallbacks
- MockDobot: lightweight mock used during development/testing

Usage:
    from dobot import DobotController
    rc = DobotController(port='COM3', dry_run=True)
    rc.connect()
    rc.move_to_safe_home()
    rc.pick_and_lift(x, y, z)
    rc.place_and_release(x, y, z)
    rc.disconnect()

"""
from typing import Optional
import time

try:
    from pydobot import Dobot
except Exception:
    Dobot = None


class MockDobot:
    """A very small mock of the Dobot API used by the original script.

    Provides the methods used in the project: move_to and suck.
    This mock logs calls and simulates small delays.
    """

    def __init__(self):
        self.connected = True

    def move_to(self, x, y, z, r=0.0):
        print(f"[MockDobot] move_to(x={x}, y={y}, z={z}, r={r})")
        time.sleep(0.1)

    def suck(self, on: bool):
        print(f"[MockDobot] suck({'ON' if on else 'OFF'})")
        time.sleep(0.05)

    def disconnect(self):
        print("[MockDobot] disconnect()")
        self.connected = False


class DobotController:
    def __init__(self, port: Optional[str] = None, dry_run: bool = False):
        self.port = port
        self.device = None
        self.dry_run = dry_run

    def connect(self):
        if self.dry_run:
            self.device = MockDobot()
            return

        if Dobot is None:
            raise RuntimeError("pydobot not available; set dry_run=True or install pydobot")

        if self.port is None:
            raise RuntimeError("Dobot serial port must be provided to connect")

        # create real device
        self.device = Dobot(port=self.port)  # replace "COM11" with self.port for actual use

    def disconnect(self):
        if self.device is None:
            return
        try:
            # mock has disconnect, real pydobot may have close/disconnect method
            if hasattr(self.device, 'disconnect'):
                self.device.disconnect()
            elif hasattr(self.device, 'close'):
                self.device.close()
        except Exception:
            pass
        finally:
            self.device = None

    def move_to(self, x: float, y: float, z: float, r: float = 0.0):
        if self.device is None:
            raise RuntimeError("Device not connected")
        try:
            self.device.move_to(x=x, y=y, z=z, r=r)
        except Exception as e:
            print(f"Dobot move_to error: {e}")

    def move_to_safe_home(self):
        # safe home pose; adjust for your robot
        try:
            self.move_to(x=245, y=0, z=100, r=0.0)
            time.sleep(0.5)
            self.move_to(x=245, y=0, z=0, r=0.0)
        except Exception:
            pass
    
    def return_to_home_position(self):
        """Return to the specific home position after each move."""
        if self.dry_run:
            print("[MOCK ROBOT] 🏠 Returning to home position (245.0, 0.0, -0.0)")
            return
            
        import config
        try:
            home = config.DOBOT_SAFE_HOME
            print(f"🏠 Returning to home position ({home['x']}, {home['y']}, {home['z']})")
            self.move_to(x=home['x'], y=home['y'], z=home['z'], r=home['r'])
            time.sleep(0.5)
            print("✅ Robot returned to home position")
        except Exception as e:
            print(f"⚠️ Error returning to home position: {e}")

    def vacuum_on(self):
        if self.device is None:
            raise RuntimeError("Device not connected")
        try:
            self.device.suck(True)
        except Exception as e:
            print(f"Dobot vacuum_on error: {e}")

    def vacuum_off(self):
        if self.device is None:
            raise RuntimeError("Device not connected")
        try:
            self.device.suck(False)
        except Exception as e:
            print(f"Dobot vacuum_off error: {e}")

    # High-level pick/place helpers
    def pick_and_lift(self, approach_x: float, approach_y: float, approach_z: float, pick_z: float, lift_z: float = None):
        """Move to approach, lower to pick_z, turn vacuum on, and lift to lift_z or approach_z."""
        if lift_z is None:
            lift_z = approach_z
        self.move_to(approach_x, approach_y, approach_z)
        time.sleep(0.5)
        self.move_to(approach_x, approach_y, pick_z)
        time.sleep(0.3)
        self.vacuum_on()
        time.sleep(0.2)
        self.move_to(approach_x, approach_y, lift_z)

    def place_and_release(self, place_x: float, place_y: float, place_z: float, retreat_z: float = None):
        """Move to place, lower to place_z, release vacuum, and retreat."""
        if retreat_z is None:
            retreat_z = place_z + 40
        self.move_to(place_x, place_y, retreat_z)
        time.sleep(0.3)
        self.move_to(place_x, place_y, place_z)
        time.sleep(0.2)
        self.vacuum_off()
        time.sleep(0.2)
        self.move_to(place_x, place_y, retreat_z)


# quick sanity check when run directly
if __name__ == '__main__':
    print('dobot.py demo: creating MockDobot')
    rc = DobotController(dry_run=False)
    rc.connect()
    rc.move_to_safe_home()
    rc.pick_and_lift(224, 0, -40, -48)
    rc.place_and_release(224, 10, -48)
    rc.disconnect()
