# Online Exam Monitoring – Intelligent Proctoring System

## Context / Problem

Traditional exam proctoring is labor-intensive, requiring human supervisors to monitor students continuously, which is costly, subjective, and prone to errors. Remote and online examinations have further complicated this challenge, making it difficult to ensure academic integrity without invasive surveillance or expensive third-party services.

The Online Exam Monitoring system solves this problem by providing an intelligent, AI-powered proctoring solution that automatically detects potential fraud through facial recognition, gaze tracking, and behavioral analysis. The system enables institutions to conduct secure online evaluations with real-time monitoring, automated fraud detection, and comprehensive reporting—all while maintaining student privacy and reducing operational costs.

## Global Architecture

The system is built on a modern full-stack architecture with two main components:

### Backend (FastAPI)

- **Authentication Service**: 2FA authentication with face verification
- **AI Processing Engine**: Real-time facial recognition and fraud detection
- **Session Management**: Tracking student exam sessions with comprehensive logging
- **Scoring System**: Automated calculation of integrity scores based on detected anomalies
- **Admin Dashboard**: Supervision tools for monitoring all exams in real-time
- **Database**: PostgreSQL with pgvector extension for facial embeddings

### Frontend (Next.js)

- **Student Portal**: Dashboard, live exam monitoring, and session history
- **Admin Panel**: User management, exam scheduling, and real-time supervision
- **Real-time Webcam Integration**: Continuous video capture and analysis
- **Responsive UI**: Modern interface with animations and real-time feedback
- **Authentication Flow**: Two-step login with facial verification

**Data Flow:**

```
Student Login → Face Verification → Exam Session Start →
Continuous Frame Analysis (every second) →
Facial Identity Check (every 5 seconds) →
Alert Detection & Logging →
Session End → Score Calculation →
Admin Review & Validation
```

## Tech Stack

### Backend

- **Python 3.8+**
- **FastAPI** – High-performance async web framework
- **PostgreSQL** – Primary relational database
- **pgvector** – Vector similarity search for facial embeddings
- **SQLAlchemy** – ORM for database operations
- **Pydantic** – Data validation and schemas
- **PyJWT** – JSON Web Token authentication
- **bcrypt** – Password hashing

### AI/Computer Vision

- **InsightFace** – Face detection, recognition, and embedding generation
  - RetinaFace – Multi-scale face detection
  - ArcFace – 512-dimensional face embeddings
- **MediaPipe** – Facial landmark detection and head pose estimation
- **OpenCV (cv2)** – Image processing and manipulation
- **NumPy** – Numerical computations

### Frontend

- **Next.js 14** – React framework with App Router
- **TypeScript** – Type-safe JavaScript
- **Tailwind CSS** – Utility-first styling framework
- **Zustand** – Lightweight state management
- **Axios** – HTTP client for API requests
- **React Webcam** – Real-time video capture
- **Recharts** – Data visualization and charts
- **Sonner** – Toast notifications
- **Lucide React** – Icon library
- **date-fns** – Date/time utilities

### DevOps & Tools

- **Uvicorn** – ASGI server for FastAPI
- **python-multipart** – File upload handling
- **CORS middleware** – Cross-origin resource sharing

## Key Features

### 🔐 Two-Factor Authentication (2FA)

1. **Step 1**: Login with student ID (matricule) + password
2. **Step 2**: Facial verification via webcam using ArcFace embeddings
3. **Token System**: JWT-based access tokens with refresh token rotation
4. **User Verification**: Admin approval system for new accounts

### 👨‍🎓 Student Features

#### Dashboard & Analytics

- **Personal Statistics**: Session completion rate, average scores, fraud detection history
- **Performance Metrics**: Best/worst scores, concentration rates, alert distribution
- **Upcoming Exams**: View scheduled evaluations within 7 days
- **Recent Sessions**: Access last 5 exam sessions with detailed scores
- **Progress Tracking**: 30-day performance graphs
- **Leaderboard Position**: Ranking among all students

#### Live Exam Monitoring

- **Real-time Video Capture**: Continuous webcam feed during exams
- **Frame Analysis**: AI processing every second (1 FPS)
- **Facial Verification**: Identity checks every 5 seconds (150 frames)
- **Attention Tracking**: Live attention score updates
- **Alert System**: Real-time notifications for detected anomalies
- **Event Logging**: Automatic recording of all suspicious activities

#### Profile Management

- **Update Personal Information**: Edit name and profile details
- **Password Change**: Secure password update with validation
- **Facial Re-enrollment**: Update face embeddings if needed
- **Session History**: Complete audit trail of all exam attempts

### 👨‍💼 Admin Features

#### Comprehensive Dashboard

- **Global Statistics**:
  - Total users, students, admins
  - Face enrollment rates
  - User verification statistics
  - Active/completed/interrupted sessions
  - Evaluation counts by status
- **Active Sessions Monitor**: Real-time view of ongoing exams with alert counts
- **Suspicious Sessions**: Automatic flagging of sessions with scores < 50
- **Upcoming Evaluations**: 7-day schedule overview
- **Top Performers**: Student leaderboard with average scores
- **Daily Metrics**: Today's completed sessions

#### User Management

- **Create Users**: Batch or individual user creation with facial enrollment
- **Verify Accounts**: Approve new user registrations
- **Update Profiles**: Modify user information and roles
- **Re-enrollment**: Update facial embeddings for users
- **Delete Users**: Remove accounts with cascade deletion
- **View Unverified**: List pending account approvals

#### Evaluation Management

- **Create Exams**: Schedule evaluations with date, duration, name
- **Student Registration**: Assign students to specific exams
- **Update/Cancel**: Modify exam details or change status
- **Delete Evaluations**: Remove with associated data cleanup
- **View Details**: Access student lists and session statistics

#### Session Supervision

- **Monitor All Sessions**: View every exam attempt across the platform
- **Session Details**: Access complete logs, scores, and alerts
- **Invalidate Sessions**: Mark sessions as invalid due to fraud
- **Alert Analysis**: Review all detected anomalies with timestamps

### 🤖 AI-Powered Fraud Detection

#### Facial Recognition

- **Face Detection**: RetinaFace detects faces with 95%+ accuracy
- **Embedding Generation**: 512-dimensional ArcFace vectors
- **Identity Verification**: Cosine similarity matching (threshold: 0.6)
- **Multi-face Detection**: Alerts when multiple people detected

#### Gaze Tracking

- **MediaPipe Integration**: 468 facial landmark detection
- **Head Pose Estimation**: Pitch, yaw, roll angles
- **Gaze Direction**: Eye movement tracking
- **Off-screen Detection**: Alerts when student looks away

#### Alert Categories

1. **no_face_detected** (-10 points): Student disappeared from frame
2. **multiple_faces** (-15 points): Additional people detected
3. **gaze_off_screen** (-5 points): Looking away from screen
4. **eyes_closed** (-3 points): Eyes closed for extended period
5. **head_turned_away** (-8 points): Head rotated beyond threshold
6. **face_mismatch** (-20 points): Different person detected
7. **tab_switch** (-10 points): Browser tab changed
8. **fullscreen_exit** (-12 points): Exited fullscreen mode

### 📊 Intelligent Scoring System

#### Score Calculation

```
Base Score: 100 points
Final Score = 100 - (Sum of Penalties)
Minimum Score: 0 (capped)
```

#### Score Interpretation

- **90-100**: Excellent – Clean session, no concerns
- **70-89**: Good – Minor distractions, acceptable
- **50-69**: Suspicious – Requires manual review
- **0-49**: Failed – High fraud probability, session invalidated

#### Metrics Tracked

- **Attention Score**: Percentage of frames with focused gaze (0-1)
- **Total Frames Analyzed**: Complete frame count
- **Concentrated Frames**: Frames with proper attention
- **Distracted Frames**: Frames with detected issues
- **Alert Breakdown**: Count by type (gaze, eyes, faces, absence)
- **Fraud Count**: Total number of severe violations

## Installation & Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Node.js 18+ and npm/yarn
- PostgreSQL 12+
- Webcam (for facial verification and monitoring)
- Modern browser (Chrome/Firefox/Safari)

### Backend Setup

#### 1. Install PostgreSQL and pgvector

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib

# Install pgvector extension
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

#### 2. Create Database

```bash
# Create database
sudo -u postgres createdb surveillance_db

# Enable pgvector extension
sudo -u postgres psql -d surveillance_db -c "CREATE EXTENSION vector;"
```

#### 3. Clone and Configure Backend

```bash
git clone <repository-url>
cd online-monitoring/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://postgres:password@localhost:5432/surveillance_db
SECRET_KEY=$(openssl rand -hex 32)
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
FACE_DETECTION_THRESHOLD=0.5
FACE_SIMILARITY_THRESHOLD=0.6
GAZE_DEVIATION_THRESHOLD=0.3
HEAD_POSE_THRESHOLD=30.0
DEBUG=True
CORS_ORIGINS=["http://localhost:3000"]
EOF
```

#### 4. Initialize Database

```bash
# Run migrations (create tables)
python -m app.database.init_db

# Or if using Alembic:
alembic upgrade head
```

#### 5. Start Backend Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# API will be available at:
# - Main API: http://localhost:8000
# - Swagger Docs: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

### Frontend Setup

#### 1. Install Dependencies

```bash
cd ../frontend

# Install packages
npm install
# or
yarn install
```

#### 2. Configure Environment

```bash
# Create .env.local
cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
EOF
```

#### 3. Start Development Server

```bash
npm run dev
# or
yarn dev

# Frontend will be available at: http://localhost:3000
```

### Testing the System

#### Create Admin Account (Backend)

```bash
# Using Python script
python -c "
from app.database.db import SessionLocal
from app.services.user_service import UserService
import cv2

db = SessionLocal()
user_service = UserService()

# Create admin without face enrollment
result = user_service.register_user(
    db,
    nom='Admin User',
    matricule='ADMIN001',
    password='admin123',
    role='ADMIN',
    face_images=None
)
print(result)
db.close()
"
```

#### Or via API (after creating first admin manually):

```bash
curl -X POST http://localhost:8000/api/admin/users \
  -H "Authorization: Bearer <admin_token>" \
  -F "nom=John Doe" \
  -F "matricule=STUDENT001" \
  -F "password=password123" \
  -F "role=STUDENT"
```

#### Test Authentication Flow

1. **Register Student**: Go to registration page or use admin panel
2. **Upload Face Photos**: Minimum 3 photos for enrollment
3. **Login Step 1**: Enter matricule + password
4. **Login Step 2**: Face verification via webcam
5. **Access Granted**: Redirected to dashboard

#### Test Exam Session

1. **Admin Creates Evaluation**:
   - POST `/api/admin/evaluations`
   - Set date, duration, name
2. **Admin Registers Students**:
   - POST `/api/admin/evaluations/{id}/students`
3. **Student Starts Session**:
   - Navigate to dashboard
   - Select evaluation
   - Click "Start Session"
4. **Live Monitoring**:
   - Webcam activates automatically
   - Frames analyzed every second
   - Face verified every 5 seconds
   - Alerts shown in real-time
5. **End Session**:
   - Click "End Session"
   - View final score and detailed report

### Troubleshooting

#### Backend Issues

**Database Connection Error**

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U postgres -d surveillance_db -c "SELECT 1;"
```

**pgvector Extension Missing**

```bash
# Reinstall extension
cd pgvector
sudo make install
psql -d surveillance_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

**AI Models Not Loading**

```bash
# InsightFace downloads models on first run
# Ensure internet connection
# Check ~/.insightface/models/ directory

# If issues persist, manually download:
mkdir -p ~/.insightface/models
# Download from: https://github.com/deepinsight/insightface
```

#### Frontend Issues

**CORS Errors**

- Ensure backend CORS middleware allows `http://localhost:3000`
- Check `.env.local` has correct `NEXT_PUBLIC_API_URL`

**Webcam Not Working**

- Grant camera permissions in browser
- Check browser console for errors
- Try different browser (Chrome recommended)
- Use HTTPS in production

**Token Expired**

- Refresh token should auto-renew
- Clear browser localStorage if issues persist
- Check token expiry settings in backend `.env`

## Limitations & Future Improvements

### Current Limitations

#### 1. Technical Constraints

- **Single User Sessions**: Cannot handle multiple students simultaneously per device
- **CPU-Only Processing**: No GPU acceleration implemented (slower inference)
- **Network Dependency**: Requires stable internet for continuous monitoring
- **Storage**: Frame-by-frame storage not implemented (only logs)
- **Browser Compatibility**: Best performance on Chrome/Firefox
- **Mobile Support**: Limited functionality on smartphones

#### 2. AI Model Limitations

- **Lighting Sensitivity**: Poor lighting affects face detection accuracy
- **Occlusion**: Masks, glasses, hands can interfere with recognition
- **Head Pose**: Extreme angles reduce accuracy
- **Demographic Bias**: Pre-trained models may have cultural biases
- **False Positives**: Innocent behaviors may trigger alerts

#### 3. Privacy & Security

- **Data Retention**: No automatic deletion of old session data
- **Encryption**: Video frames not encrypted in transit
- **Audit Logs**: Limited admin action logging
- **GDPR Compliance**: Needs additional privacy controls
- **Consent Management**: Basic implementation only

#### 4. Functional Gaps

- **No Screen Recording**: Only face monitoring, not screen activity
- **No Audio Monitoring**: Cannot detect voice communication
- **No Browser Lockdown**: Students can use other apps/tabs
- **Manual Review Tools**: Limited interface for reviewing flagged sessions
- **No Appeals Process**: Students cannot contest scores

### Planned Improvements

#### Phase 1: Core Enhancements (0-3 months)

1. **Performance Optimization**
   - Implement GPU acceleration (CUDA/cuDNN)
   - Add model quantization to reduce size by 60%
   - Implement frame batching for parallel processing
   - Use WebAssembly for client-side preprocessing
   - Add Redis caching for frequently accessed data

2. **Enhanced Fraud Detection**
   - **Screen Recording**: Capture screen activity with OBS integration
   - **Audio Monitoring**: Detect voice/background noise with audio classifiers
   - **Object Detection**: Identify phones, books, notes using YOLO
   - **Browser Lockdown**: Implement full-screen enforcement with JavaScript APIs
   - **Keystroke Analysis**: Detect copy-paste patterns

3. **Security Hardening**
   - End-to-end encryption for video streams (WebRTC)
   - Two-factor authentication with TOTP (Google Authenticator)
   - Rate limiting on all API endpoints
   - Input sanitization and SQL injection prevention
   - CSRF token implementation

#### Phase 2: Advanced Features (3-6 months)

4. **AI Model Improvements**
   - Fine-tune models on diverse demographic datasets
   - Implement adaptive thresholds based on lighting conditions
   - Add temporal analysis (behavior patterns over time)
   - Emotion detection to identify stress/cheating signals
   - Anomaly detection using unsupervised learning

5. **Admin & Reporting Tools**
   - **Video Playback**: Review session recordings with timestamps
   - **Alert Annotations**: Admin can mark false positives
   - **Bulk Actions**: Process multiple sessions simultaneously
   - **Custom Reports**: Export PDF/CSV with detailed analytics
   - **Dashboard Customization**: Drag-and-drop widget layout
   - **Notification System**: Email/SMS alerts for critical events

6. **Student Experience**
   - **Practice Mode**: Test setup without recording
   - **Pre-exam Checklist**: Lighting, camera, internet speed tests
   - **Appeals Process**: Submit review requests with explanations
   - **Progress Insights**: Personalized improvement recommendations
   - **Exam Timer**: Countdown with warnings

#### Phase 3: Enterprise Features (6-12 months)

7. **Multi-tenancy & Scalability**
   - Support for multiple institutions on one platform
   - Tenant isolation with separate databases
   - Horizontal scaling with load balancers
   - Containerization with Docker + Kubernetes
   - CDN integration for global deployment

8. **Integration Ecosystem**
   - **LMS Integration**: Moodle, Canvas, Blackboard connectors
   - **SSO Support**: SAML, OAuth2, LDAP authentication
   - **Webhook APIs**: Real-time event notifications
   - **Third-party Proctoring**: FallBack to human proctors for disputes
   - **Payment Gateway**: Subscription billing for institutions

9. **Advanced Analytics**
   - **Predictive Modeling**: Identify at-risk students before cheating
   - **Behavioral Biometrics**: Typing patterns, mouse movements
   - **Trend Analysis**: Institution-wide fraud patterns
   - **AI Explainability**: LIME/SHAP for alert justifications
   - **Comparative Benchmarking**: Cross-institution statistics

#### Phase 4: Research & Innovation (12+ months)

10. **Next-Generation AI**
    - **3D Face Recognition**: Prevent photo/video spoofing
    - **Liveness Detection**: Anti-spoofing with depth sensors
    - **Multimodal Fusion**: Combine face, voice, behavior, screen
    - **Federated Learning**: Privacy-preserving model training
    - **Continual Learning**: Models improve from new data

11. **Accessibility & Inclusivity**
    - **Alternative Proctoring**: Options for students with disabilities
    - **Screen Reader Support**: Full WCAG 2.1 AA compliance
    - **Multilingual Interface**: Support 20+ languages
    - **Low-bandwidth Mode**: Optimized for slow connections
    - **Offline Capabilities**: Record locally, sync later

12. **Research & Compliance**
    - Clinical validation studies with educational institutions
    - Publish peer-reviewed papers on methodology
    - ISO 27001 certification for data security
    - SOC 2 Type II compliance
    - FERPA and GDPR full compliance documentation

## API Endpoints Summary

### Authentication (`/api/auth`)

- `POST /login` – Step 1: Matricule + password → partial token
- `POST /face-verify` – Step 2: Face verification → access token
- `POST /register` – New user registration with facial enrollment
- `POST /refresh` – Refresh access token
- `POST /logout` – Invalidate tokens
- `GET /me` – Get current user info

### Student Routes (`/api/user`)

- `GET /dashboard` – Complete student dashboard with statistics
- `GET /profile` – User profile details
- `PUT /profile` – Update profile information
- `PUT /profile/password` – Change password
- `GET /evaluations` – List enrolled evaluations
- `POST /sessions/start` – Start exam session
- `POST /sessions/{id}/analyze-frame` – Analyze video frame
- `POST /sessions/{id}/events` – Log custom events
- `POST /sessions/{id}/end` – End session and calculate score
- `GET /sessions` – List personal session history
- `GET /sessions/{id}` – Get session details

### Admin Routes (`/api/admin`)

- `GET /dashboard` – Admin supervision dashboard
- `GET /users/unverified` – List pending user approvals
- `POST /users/{id}/verify` – Approve user account
- `POST /users/{id}/unverify` – Revoke user access
- `POST /users` – Create new user
- `GET /users` – List all users
- `GET /users/{id}` – Get user details
- `PUT /users/{id}` – Update user
- `DELETE /users/{id}` – Delete user
- `POST /evaluations` – Create evaluation
- `GET /evaluations` – List all evaluations
- `GET /evaluations/{id}` – Get evaluation details
- `PUT /evaluations/{id}` – Update evaluation
- `DELETE /evaluations/{id}` – Delete evaluation
- `POST /evaluations/{id}/students` – Register students
- `DELETE /evaluations/{id}/students/{user_id}` – Unregister student
- `GET /sessions` – List all sessions
- `GET /sessions/{id}` – Get session details
- `POST /sessions/{id}/invalidate` – Invalidate session

## Contributing

We welcome contributions! Please follow these guidelines:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for new functionality
4. Ensure all tests pass
5. Commit with clear messages (`git commit -m 'Add amazing feature'`)
6. Push to branch (`git push origin feature/amazing-feature`)
7. Open Pull Request with detailed description

### Development Standards

- **Python**: Follow PEP 8, use type hints
- **TypeScript**: Enable strict mode, no `any` types
- **Testing**: Minimum 80% code coverage
- **Documentation**: Update README and API docs
- **Security**: Run `bandit` and `safety` checks

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Acknowledgments

- **InsightFace** – Face recognition models (RetinaFace, ArcFace)
- **MediaPipe** – Facial landmark detection
- **FastAPI** – Modern Python web framework
- **Next.js Team** – React framework
- **PostgreSQL** – Robust database system
- **pgvector** – Vector similarity search

## Disclaimer

⚠️ **Educational and Institutional Use Only**

This system is designed for legitimate educational proctoring purposes only. Users must:

- Obtain proper consent from all participants
- Comply with local data protection laws (GDPR, FERPA, etc.)
- Implement appropriate privacy safeguards
- Provide transparency about monitoring practices
- Allow students to contest results

The developers are not responsible for misuse, privacy violations, or legal issues arising from deployment. Always consult legal counsel before implementing automated proctoring systems.

---

**Built for academic integrity • Powered by AI • Designed with privacy in mind**
