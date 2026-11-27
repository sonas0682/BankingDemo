import asyncio, bcrypt
from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.exc import OperationalError
from app.database import SessionLocal, User, LoginAudit
from app.logging.events import event, mask, Timer
from app.services import risk_service, session_service
from app.config import RATE_LIMIT

async def login(username, password, correlation_id, incident=False, inject_db=False):
    with Timer() as total:
        event('auth_service','authentication_started','Credential validation started',correlation_id=correlation_id,username_masked=mask(username))
        db=SessionLocal()
        try:
            if inject_db: raise OperationalError('SELECT users',{},Exception('database is locked'))
            user=db.query(User).filter(User.username==username).first()
            event('database','credential_lookup','User credential lookup',correlation_id=correlation_id,username_masked=mask(username))
            if not user: raise HTTPException(401, detail={'error_code':'INVALID_CREDENTIALS','message':'Invalid user ID or password'})
            if user.account_status=='LOCKED': raise HTTPException(423, detail={'error_code':'ACCOUNT_LOCKED','message':'This account is locked'})
            if user.account_status=='DISABLED': raise HTTPException(403, detail={'error_code':'ACCOUNT_DISABLED','message':'This account is disabled'})
            if user.failed_login_count >= RATE_LIMIT: raise HTTPException(429, detail={'error_code':'RATE_LIMITED','message':'Too many login attempts'})
            if not await asyncio.to_thread(bcrypt.checkpw, password.encode(), user.password_hash.encode()):
                user.failed_login_count += 1; db.commit(); raise HTTPException(401, detail={'error_code':'INVALID_CREDENTIALS','message':'Invalid user ID or password'})
            await risk_service.validate_login(username, incident)
            user.failed_login_count=0; user.last_login=datetime.utcnow(); db.commit()
            sid=session_service.create(username, correlation_id)
            result={'session_id':sid,'username':user.username,'full_name':user.full_name}
            event('auth_service','authentication_success','Authentication successful',correlation_id=correlation_id,session_id=sid,username_masked=mask(username),http_status=200)
            _audit(db, username, sid, correlation_id,'SUCCESS',200,None,total.ms); return result
        except TimeoutError as exc:
            # Downstream risk validation is unavailable, not an internal authentication error.
            event('auth_service','risk_validation_timeout','Risk validation timed out',level='ERROR',correlation_id=correlation_id,username_masked=mask(username),http_status=503,error_code='RISK_SERVICE_UNAVAILABLE',exception_type=type(exc).__name__)
            _audit(db, username, None, correlation_id, 'FAILURE', 503, 'RISK_SERVICE_UNAVAILABLE', total.ms)
            raise HTTPException(503, detail={'error_code':'RISK_SERVICE_UNAVAILABLE','message':'Authentication verification is temporarily unavailable'})
        except OperationalError as exc:
            event('database','database_error','Database operation unavailable',level='ERROR',correlation_id=correlation_id,username_masked=mask(username),exception_type=type(exc).__name__,error_code='DATABASE_UNAVAILABLE')
            raise HTTPException(503, detail={'error_code':'DATABASE_UNAVAILABLE','message':'Service temporarily unavailable'})
        except HTTPException as exc:
            event('security','authentication_failure','Expected authentication outcome',correlation_id=correlation_id,username_masked=mask(username),http_status=exc.status_code,error_code=exc.detail['error_code'])
            _audit(db,username,None,correlation_id,'FAILURE',exc.status_code,exc.detail['error_code'],total.ms); raise
        except Exception as exc:
            event('auth_service','authentication_exception','Unhandled authentication exception',level='ERROR',correlation_id=correlation_id,username_masked=mask(username),http_status=500,exception_type=type(exc).__name__)
            raise
        finally: db.close()
def _audit(db, username,sid,cid,result,status,reason,latency):
    try:
        # Minor seeded issue: one special profile demonstrates a non-blocking audit persistence failure.
        if username == 'user149' and result == 'SUCCESS':
            raise RuntimeError('simulated audit write failure')
        db.add(LoginAudit(username=username,session_id=sid,correlation_id=cid,result=result,http_status=status,failure_reason=reason,latency_ms=latency)); db.commit()
    except Exception as exc: db.rollback(); event('database','audit_write_failure','Login audit write failed; login result retained',level='ERROR',correlation_id=cid,exception_type=type(exc).__name__)
