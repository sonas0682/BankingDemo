import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bcrypt
from app.database import Base, engine, SessionLocal, User, Account
from app.config import DATA_DIR
from app.logging.events import event

def password(i): return f'Password{i:03d}!'
def seed():
    DATA_DIR.mkdir(exist_ok=True); Base.metadata.drop_all(engine); Base.metadata.create_all(engine); db=SessionLocal()
    for i in range(1,151):
        status='ACTIVE' if i<=110 else 'LOCKED' if i<=125 else 'DISABLED' if i<=135 else 'ACTIVE'
        # Low work factor keeps deterministic local reset/demo runs fast; this is not production banking.
        user=User(username=f'user{i:03d}',password_hash=bcrypt.hashpw(password(i).encode(),bcrypt.gensalt(rounds=4)).decode(),full_name=f'Demo Customer {i:03d}',account_status=status,customer_segment=['RETAIL','PREFERRED','STUDENT'][i%3])
        db.add(user); db.flush()
        db.add_all([Account(user_id=user.id,account_type='CHECKING',masked_account_number=f'****{1000+i:04d}',balance=round(1000+i*17.35,2)),Account(user_id=user.id,account_type='SAVINGS',masked_account_number=f'****{5000+i:04d}',balance=round(5000+i*23.1,2))])
    db.commit(); db.close(); event('startup','database_seeded','Deterministic demo users seeded',user_count=150)
    print('Created data/banking_demo.db with 150 deterministic dummy users.')
if __name__=='__main__': seed()
