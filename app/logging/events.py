import json, logging, time
from datetime import datetime, timezone
from pathlib import Path
from app.config import LOG_DIR

COMPONENT_FILES = {'startup':'startup.log','ui':'ui.log','api_gateway':'api_gateway.log','auth_service':'auth_service.log','database':'database.log','session':'session.log','dashboard':'dashboard.log','security':'security.log','performance':'performance.log'}

def mask(username):
    return (username[:2] + '***') if username else None

def event(component, event_type, message, **fields):
    LOG_DIR.mkdir(exist_ok=True)
    payload = {'timestamp': datetime.now(timezone.utc).isoformat(), 'level': fields.pop('level','INFO'), 'component':component, 'event_type':event_type, 'message':message, **{k:v for k,v in fields.items() if v is not None}}
    with (LOG_DIR / COMPONENT_FILES[component]).open('a', encoding='utf-8') as f:
        f.write(json.dumps(payload, default=str) + '\n')
    return payload

class Timer:
    def __enter__(self): self.start=time.perf_counter(); self.ms=0; return self
    def __exit__(self,*_): self.ms=round((time.perf_counter()-self.start)*1000,2)
