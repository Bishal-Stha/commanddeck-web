import psutil
import datetime
from typing import List, Dict, Any, Optional

def get_system_telemetry() -> Dict[str, Any]:
    try:
        ram = psutil.virtual_memory().percent
    except Exception:
        ram = 0.0
    try:
        disk = psutil.disk_usage('/').percent
    except Exception:
        disk = 0.0

    # Check omniroute status on port 20128 or similar if needed, or simple check
    omniroute_status = True
    try:
        # Quick socket check or mock
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        result = s.connect_ex(('127.0.0.1', 20128))
        omniroute_status = (result == 0)
        s.close()
    except Exception:
        omniroute_status = False

    return {
        "ram_percent": float(ram),
        "disk_percent": float(disk),
        "omniroute_status": omniroute_status,
        "subagent_events_tail": [
            {"timestamp": datetime.datetime.now().isoformat(), "event": "Telemetry check OK"}
        ],
        "projects": ["Aftermath Docs", "Observer Central", "@the12thrhino"]
    }

def repack_schedule_blocks(blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Deterministic time-block repacking algorithm:
    Takes a list of schedule blocks (or events) with start_time, end_time, etc.,
    sorts them chronologically by start_time, resolves overlaps or packs them tightly
    while respecting locked blocks if specified.
    """
    if not blocks:
        return []

    # Sort blocks by start_time
    # Time format assumed "HH:MM" or ISO datetime strings
    sorted_blocks = sorted(blocks, key=lambda x: x.get("start_time", "00:00"))

    repacked = []
    current_end = None

    for block in sorted_blocks:
        b = dict(block)
        start = b.get("start_time", "08:00")
        end = b.get("end_time", "09:00")

        # If there is a current_end and this block is not locked and overlaps, adjust start
        if current_end and not b.get("is_locked", False):
            if start < current_end:
                # Calculate duration
                try:
                    fmt = "%H:%M"
                    t_start = datetime.datetime.strptime(start, fmt)
                    t_end = datetime.datetime.strptime(end, fmt)
                    duration = max(30, int((t_end - t_start).total_seconds() / 60))

                    t_curr = datetime.datetime.strptime(current_end, fmt)
                    new_start_dt = t_curr
                    new_end_dt = new_start_dt + datetime.timedelta(minutes=duration)

                    b["start_time"] = new_start_dt.strftime(fmt)
                    b["end_time"] = new_end_dt.strftime(fmt)
                except Exception:
                    pass

        repacked.append(b)
        current_end = b.get("end_time")

    return repacked
