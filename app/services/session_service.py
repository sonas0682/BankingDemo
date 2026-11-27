import uuid
from datetime import datetime, timezone
from app.logging.events import event, mask
SESSIONS = {}
def create(username, correlation_id):
    sid=str(uuid.uuid4()); SESSIONS[sid]={'username':username,'created_at':datetime.now(timezone.utc).isoformat()}
    event('session','session_created','Session created',correlation_id=correlation_id,session_id=sid,username_masked=mask(username)); return sid
def get(sid): return SESSIONS.get(sid)
def remove(sid): SESSIONS.pop(sid,None)
