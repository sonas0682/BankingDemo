import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from app.database import Base, engine
from app.logging.events import event, mask, Timer, COMPONENT_FILES
from app.services.auth_service import login
from app.services import session_service, dashboard_service

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    for filename in COMPONENT_FILES.values():
        (Path('logs') / filename).touch(exist_ok=True)
    event('startup','application_started','Banking Login Incident Demo started'); yield
app=FastAPI(title='Banking Login Incident Demo',lifespan=lifespan)
templates=Jinja2Templates(directory='app/templates'); app.mount('/static',StaticFiles(directory='app/static'),name='static')
class LoginPayload(BaseModel): username:str; password:str; incident_mode:bool=False; inject_db_error:bool=False
@app.middleware('http')
async def telemetry(request:Request, call_next):
    cid=request.headers.get('X-Correlation-ID',str(uuid.uuid4())); request.state.correlation_id=cid
    with Timer() as t:
        try: response=await call_next(request)
        except Exception as exc:
            event('api_gateway','unhandled_request_error','Internal Server Error',level='ERROR',correlation_id=cid,endpoint=request.url.path,http_method=request.method,http_status=500,exception_type=type(exc).__name__)
            response=JSONResponse(status_code=500,content={'detail':{'error_code':'INTERNAL_ERROR','message':'An unexpected error occurred'}})
    response.headers['X-Correlation-ID']=cid
    event('api_gateway','request_completed','API request completed',correlation_id=cid,http_method=request.method,endpoint=request.url.path,http_status=response.status_code,latency_ms=t.ms)
    event('performance','request_latency','Request latency recorded',correlation_id=cid,endpoint=request.url.path,http_status=response.status_code,latency_ms=t.ms)
    return response
@app.get('/',response_class=HTMLResponse)
async def home(request:Request): event('ui','login_page_viewed','Login page displayed',correlation_id=request.state.correlation_id); return templates.TemplateResponse('login.html',{'request':request})
@app.post('/api/login')
async def api_login(payload:LoginPayload,request:Request): return await login(payload.username,payload.password,request.state.correlation_id,payload.incident_mode,payload.inject_db_error)
def auth_request(request):
    sid=request.headers.get('X-Session-ID'); s=session_service.get(sid)
    if not s: raise HTTPException(401,detail={'error_code':'INVALID_SESSION','message':'Please sign in again'})
    return sid,s
@app.get('/api/dashboard')
async def api_dashboard(request:Request):
    sid,s=auth_request(request); data=dashboard_service.dashboard(s['username']); event('dashboard','dashboard_returned','Dashboard data returned',correlation_id=request.state.correlation_id,session_id=sid,username_masked=mask(s['username'])); return data
@app.post('/api/logout')
async def logout(request:Request): sid,s=auth_request(request); session_service.remove(sid); event('session','logout','Session ended',correlation_id=request.state.correlation_id,session_id=sid); return {'ok':True}
@app.get('/dashboard',response_class=HTMLResponse)
async def dashboard_page(request:Request): return templates.TemplateResponse('dashboard.html',{'request':request})
@app.get('/health')
async def health(): return {'status':'healthy'}
