import os
import glob
from datetime import datetime

def get_real_telemetry():
    # Read real git repos in /home/ubuntu/projects
    try:
        project_dirs = [os.path.basename(p) for p in glob.glob('/home/ubuntu/projects/*') if os.path.isdir(p)]
    except Exception:
        project_dirs = []

    # Read real subagent events tail from ~/.local/state/subagent-logs/events.jsonl
    events = []
    events_path = os.path.expanduser('~/.local/state/subagent-logs/events.jsonl')
    try:
        if os.path.exists(events_path):
            with open(events_path, 'r') as f:
                lines = f.readlines()
                for line in lines[-20:]:
                    line = line.strip()
                    if line:
                        import json
                        try:
                            events.append(json.loads(line))
                        except Exception:
                            events.append({"raw": line})
    except Exception:
        pass

    if not events:
        events = [{"timestamp": datetime.now().isoformat(), "event": "No subagent events found"}]

    return {
        "projects": project_dirs,
        "subagent_events_tail": events
    }
