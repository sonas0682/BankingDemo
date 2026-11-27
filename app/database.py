from datetime import datetime
from sqlalchemy import create_engine, String, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from app.config import DATABASE_URL

# Short SQLite busy wait turns lock contention into the documented controlled 503 path
# instead of blocking the single local demo server for seconds per queued request.
engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False, 'timeout': 0.2}, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__='users'
    id: Mapped[int]=mapped_column(primary_key=True); username: Mapped[str]=mapped_column(String, unique=True, index=True)
    password_hash: Mapped[str]=mapped_column(String); full_name: Mapped[str]=mapped_column(String); account_status: Mapped[str]=mapped_column(String)
    failed_login_count: Mapped[int]=mapped_column(Integer, default=0); created_at: Mapped[datetime]=mapped_column(DateTime, default=datetime.utcnow)
    last_login: Mapped[datetime|None]=mapped_column(DateTime, nullable=True); customer_segment: Mapped[str]=mapped_column(String)
    accounts: Mapped[list['Account']]=relationship(back_populates='user')
class Account(Base):
    __tablename__='accounts'
    id: Mapped[int]=mapped_column(primary_key=True); user_id: Mapped[int]=mapped_column(ForeignKey('users.id'))
    account_type: Mapped[str]=mapped_column(String); masked_account_number: Mapped[str]=mapped_column(String); balance: Mapped[float]=mapped_column(Float)
    user: Mapped[User]=relationship(back_populates='accounts')
class LoginAudit(Base):
    __tablename__='login_audit'
    id: Mapped[int]=mapped_column(primary_key=True); username: Mapped[str]=mapped_column(String); session_id: Mapped[str|None]=mapped_column(String, nullable=True)
    correlation_id: Mapped[str]=mapped_column(String); login_timestamp: Mapped[datetime]=mapped_column(DateTime, default=datetime.utcnow)
    result: Mapped[str]=mapped_column(String); http_status: Mapped[int]=mapped_column(Integer); failure_reason: Mapped[str|None]=mapped_column(String, nullable=True); latency_ms: Mapped[float]=mapped_column(Float)
