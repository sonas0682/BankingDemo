from app.database import SessionLocal, User
def dashboard(username):
    db=SessionLocal()
    try:
        user=db.query(User).filter(User.username==username).first()
        return {'username':user.username,'full_name':user.full_name,'last_login':user.last_login,'accounts':[{'type':a.account_type,'number':a.masked_account_number,'balance':a.balance} for a in user.accounts]}
    finally: db.close()
