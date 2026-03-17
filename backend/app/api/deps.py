from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from ..db.base import get_db
from ..db.models import User
from ..core.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    
    print(f"🔍 DEBUG: Token reçu ({len(token)} chars)")
    payload = decode_token(token)
    if not payload:
        print("❌ DEBUG: Échec du décodage du token")
        raise credentials_exception
    
    email = payload.get("sub")
    if not email:
        print("❌ DEBUG: Aucun email (sub) dans le payload")
        raise credentials_exception
    
    print(f"🔍 DEBUG: Email du token: {email}")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        print(f"❌ DEBUG: Utilisateur {email} non trouvé en base")
        raise credentials_exception
    
    print(f"✅ DEBUG: Utilisateur {user.full_name} authentifié")
    return user

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def check_role(required_role: str):
    def role_checker(current_user: User = Depends(get_current_active_user)):
        if current_user.role != required_role and current_user.role != "admin":
            raise HTTPException(status_code=403, detail=f"Role {required_role} required")
        return current_user
    return role_checker

get_current_admin = check_role("admin")
get_current_enseignant = check_role("enseignant")
get_current_etudiant = check_role("etudiant")