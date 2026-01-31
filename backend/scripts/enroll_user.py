
import sys
import os
import cv2

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.db import SessionLocal
from app.database.models import User
from app.services.face_service import FaceService


def enroll_from_webcam(user_id: int, num_samples: int = 5):
  
    db = SessionLocal()
    
    try:
        user = db.query(User).filter(User.id_user == user_id).first()
        if not user:
            print(f"❌ Utilisateur {user_id} non trouvé")
            return
        
        print(f"📸 Enrollment facial pour: {user.nom}")
        print(f"🎥 Préparation de la webcam...")
        
        # Ouvre la webcam
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Impossible d'ouvrir la webcam")
            return
        
        images = []
        captured = 0
        
        print(f"\n📷 Capturez {num_samples} photos du visage")
        print("   Appuyez sur ESPACE pour capturer")
        print("   Appuyez sur Q pour quitter")
        
        face_service = FaceService()
        
        while captured < num_samples:
            ret, frame = cap.read()
            
            if not ret:
                print("❌ Erreur de lecture de la webcam")
                break
            
            # Affiche le nombre de captures restantes
            text = f"Photos: {captured}/{num_samples} - ESPACE pour capturer"
            cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            
            # Détection en temps réel
            detections = face_service.detect_faces(frame)
            for det in detections:
                x, y, w, h = det['bbox']
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"{det['confidence']:.2f}", (x, y-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            cv2.imshow('Enrollment Facial', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Capture avec ESPACE
            if key == ord(' '):
                if len(detections) > 0:
                    images.append(frame.copy())
                    captured += 1
                    print(f"✓ Photo {captured} capturée")
                else:
                    print("⚠️  Aucun visage détecté, réessayez")
            
            # Quitter avec Q
            elif key == ord('q'):
                print("\n❌ Enrollment annulé")
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if captured < num_samples:
            print(f"\n⚠️  Pas assez d'images ({captured}/{num_samples})")
            return
        
        # Enrollment dans la base
        print(f"\n🔄 Traitement des {len(images)} images...")
        result = face_service.enroll_user_face(db, user_id, images)
        
        if result['success']:
            print(f"✅ Enrollment réussi pour {user.nom}!")
            print(f"   Images valides: {result['num_samples']}")
        else:
            print(f"❌ Erreur: {result['message']}")
    
    finally:
        db.close()


def enroll_from_folder(user_id: int, folder_path: str):
   
    db = SessionLocal()
    
    try:
        user = db.query(User).filter(User.id_user == user_id).first()
        if not user:
            print(f"❌ Utilisateur {user_id} non trouvé")
            return
        
        print(f"📁 Enrollment facial pour: {user.nom}")
        print(f"📂 Dossier: {folder_path}")
        
        images = []
        for filename in os.listdir(folder_path):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                filepath = os.path.join(folder_path, filename)
                img = cv2.imread(filepath)
                if img is not None:
                    images.append(img)
                    print(f"  ✓ {filename}")
        
        if len(images) < 3:
            print(f"\n❌ Pas assez d'images valides ({len(images)}/3 minimum)")
            return
        
        print(f"\n🔄 Traitement de {len(images)} images...")
        
        face_service = FaceService()
        result = face_service.enroll_user_face(db, user_id, images)
        
        if result['success']:
            print(f"✅ Enrollment réussi pour {user.nom}!")
            print(f"   Images valides: {result['num_samples']}")
        else:
            print(f"❌ Erreur: {result['message']}")
    
    finally:
        db.close()


def list_users():
    db = SessionLocal()
    
    try:
        users = db.query(User).all()
        
        print("\n" + "=" * 80)
        print("👥 Liste des utilisateurs")
        print("=" * 80)
        
        for user in users:
            status = "✅ Enrolled" if user.face_enrolled else "⚠️  Non enrolled"
            print(f"{user.id_user:3d} | {user.matricule:15s} | {user.nom:30s} | {status}")
        
        print("=" * 80)
    
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Script d'enrollment facial")
    parser.add_argument('--list', action='store_true', help='Liste tous les utilisateurs')
    parser.add_argument('--user-id', type=int, help='ID de l\'utilisateur')
    parser.add_argument('--webcam', action='store_true', help='Utiliser la webcam')
    parser.add_argument('--folder', type=str, help='Dossier contenant les images')
    parser.add_argument('--samples', type=int, default=5, help='Nombre d\'images à capturer (webcam)')
    
    args = parser.parse_args()
    
    if args.list:
        list_users()
    
    elif args.user_id:
        if args.webcam:
            enroll_from_webcam(args.user_id, args.samples)
        elif args.folder:
            enroll_from_folder(args.user_id, args.folder)
        else:
            print("❌ Spécifiez --webcam ou --folder")
    
    else:
        print("Usage:")
        print("  python scripts/enroll_user.py --list")
        print("  python scripts/enroll_user.py --user-id 1 --webcam")
        print("  python scripts/enroll_user.py --user-id 1 --webcam --samples 7")
        print("  python scripts/enroll_user.py --user-id 1 --folder /path/to/images")