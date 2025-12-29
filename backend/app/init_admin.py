"""
Initialisation automatique de l'administrateur
"""
from sqlalchemy.orm import Session
from sqlalchemy import text, inspect
from app.database import engine, SessionLocal
from app.models.user import User
from app.core.security import get_password_hash


def check_column_exists(table_name: str, column_name: str) -> bool:
    """Verifie si une colonne existe dans une table"""
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns(table_name)]
    return column_name in columns


def add_admin_columns():
    """Ajoute les colonnes role et is_active si elles n'existent pas"""
    try:
        with engine.connect() as conn:
            # Verifier si les colonnes existent
            role_exists = check_column_exists('users', 'role')
            is_active_exists = check_column_exists('users', 'is_active')
            
            if not role_exists:
                print("Ajout de la colonne 'role'...")
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN role VARCHAR(20) DEFAULT 'candidat';
                """))
                conn.execute(text("""
                    CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
                """))
                conn.commit()
                print("✓ Colonne 'role' ajoutee")
            
            if not is_active_exists:
                print("Ajout de la colonne 'is_active'...")
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN is_active BOOLEAN DEFAULT true;
                """))
                conn.execute(text("""
                    CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);
                """))
                conn.commit()
                print("✓ Colonne 'is_active' ajoutee")
            
            # Mettre a jour les utilisateurs existants
            if not role_exists or not is_active_exists:
                conn.execute(text("""
                    UPDATE users 
                    SET is_active = COALESCE(is_active, true),
                        role = COALESCE(role, 'candidat')
                    WHERE is_active IS NULL OR role IS NULL;
                """))
                conn.commit()
                
    except Exception as e:
        print(f"Erreur lors de l'ajout des colonnes: {e}")


def create_default_admin():
    """Cree un compte administrateur par defaut s'il n'existe pas"""
    db = SessionLocal()
    try:
        # Verifier si l'admin existe deja
        admin_email = "admin@smarthire.com"
        existing_admin = db.query(User).filter(User.email == admin_email).first()
        
        if existing_admin:
            # Mettre a jour le role si necessaire
            if getattr(existing_admin, 'role', None) != 'admin':
                existing_admin.role = 'admin'
                existing_admin.is_active = True
                db.commit()
                print(f"✓ Compte admin mis a jour: {admin_email}")
            else:
                print(f"✓ Compte admin existe deja: {admin_email}")
            return
        
        # Creer le compte admin
        print("Creation du compte administrateur...")
        
        # Mot de passe: Admin@2025
        hashed_password = get_password_hash("Admin@2025")
        
        admin_user = User(
            email=admin_email,
            mot_de_passe=hashed_password,
            nom="System",
            prenom="Admin",
            role="admin",
            is_active=True
        )
        
        db.add(admin_user)
        db.commit()
        
        print("=" * 60)
        print("✓ Compte administrateur cree avec succes!")
        print("=" * 60)
        print(f"  Email: {admin_email}")
        print(f"  Mot de passe: Admin@2025")
        print("=" * 60)
        print("IMPORTANT: Changez ce mot de passe en production!")
        print("=" * 60)
        
    except Exception as e:
        print(f"Erreur lors de la creation de l'admin: {e}")
        db.rollback()
    finally:
        db.close()


def initialize_admin_system():
    """Initialise le systeme d'administration"""
    print("\n" + "=" * 60)
    print("INITIALISATION DU SYSTEME ADMINISTRATEUR")
    print("=" * 60)
    
    # Ajouter les colonnes necessaires
    add_admin_columns()
    
    # Creer le compte admin par defaut
    create_default_admin()
    
    print("=" * 60)
    print("Initialisation terminee!")
    print("=" * 60 + "\n")

