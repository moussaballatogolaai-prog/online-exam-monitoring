import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.db import SessionLocal, init_db
from app.database.models import User
from app.core.security import hash_password
from sqlalchemy.exc import IntegrityError


def create_default_admin():
    
    print("🔄 Initialisation de la base de données...")
    init_db()
    
    db = SessionLocal()
    
    try:
        existing_admin = db.query(User).filter(User.role == "ADMIN").first()
        
        if existing_admin:
            print("⚠️  Un administrateur existe déjà dans la base de données")
            print(f"   Nom: {existing_admin.nom}")
            print(f"   Matricule: {existing_admin.matricule}")
            return
        
        # Crée l'admin par défaut
        admin = User(
            nom="Administrateur Principal",
            matricule="ADMIN001",
            password_hash=hash_password("admin123"),
            role="ADMIN",
            face_enrolled=False,
            is_verified=True
        )
        
        db.add(admin)
        db.commit()
        db.refresh(admin)
        
        print("\n✅ Administrateur créé avec succès!")
        print("=" * 60)
        print(f"👤 Nom: {admin.nom}")
        print(f"🎫 Matricule: {admin.matricule}")
        print(f"🔑 Mot de passe: admin123")
        print(f"🛡️  Rôle: {admin.role}")
        print("=" * 60)
        print("\n⚠️  IMPORTANT : Changez le mot de passe dès la première connexion!")
        print("   Route: PUT /api/user/profile/password")
        print("\n📝 Note: L'enrollment facial n'est pas obligatoire pour les admins")
        print("   mais peut être configuré via PUT /api/admin/users/{id}")
        
    except IntegrityError:
        db.rollback()
        print("❌ Erreur: Le matricule ADMIN001 existe déjà")
    
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de la création de l'admin: {e}")
    
    finally:
        db.close()


def create_test_students():
    
    db = SessionLocal()
    
    test_students = [
        {
            "nom": "Étudiant Test 1",
            "matricule": "STU001",
            "password": "student123",
            "role": "STUDENT"
        },
        {
            "nom": "Étudiant Test 2",
            "matricule": "STU002",
            "password": "student123",
            "role": "STUDENT"
        }
    ]
    
    try:
        created_count = 0
        
        for student_data in test_students:
            existing = db.query(User).filter(
                User.matricule == student_data["matricule"]
            ).first()
            
            if existing:
                continue
            
            student = User(
                nom=student_data["nom"],
                matricule=student_data["matricule"],
                password_hash=hash_password(student_data["password"]),
                role=student_data["role"],
                face_enrolled=False
            )
            
            db.add(student)
            created_count += 1
        
        db.commit()
        
        if created_count > 0:
            print(f"\n✅ {created_count} étudiant(s) de test créé(s)")
            print("   Matricules: STU001, STU002")
            print("   Mot de passe: student123")
            print("\n⚠️  Ces comptes nécessitent un enrollment facial pour se connecter")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de la création des étudiants: {e}")
    
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Script d'initialisation de la base de données")
    print("=" * 60)
    
    create_default_admin()
    
    response = input("\n📝 Créer des étudiants de test? (o/n): ")
    if response.lower() in ['o', 'oui', 'y', 'yes']:
        create_test_students()
    
    print("\n✨ Initialisation terminée!")
    print("🚀 Vous pouvez maintenant lancer l'application:")
    print("   python -m app.main")