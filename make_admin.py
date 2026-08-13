import sys
from database import SessionLocal
from models import UserRole,User

def make_admin(username:str)->None:
    db=SessionLocal()
    try:
        user=db.query(User).filter(User.username==username).first()
        if not user:
            print(f"No user named '{username}' found. Register that user first.")
            return
        user.role = UserRole.ADMIN
        db.commit()
        print(f"'{username}' is now an ADMIN.")
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python make_admin.py <username>")
        sys.exit(1)
    make_admin(sys.argv[1])