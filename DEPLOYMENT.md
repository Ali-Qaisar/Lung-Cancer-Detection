# 🚀 Production Deployment Guide

Complete guide for deploying the AI Lung Cancer Detection System to production.

## 📋 Table of Contents
- [System Architecture](#system-architecture)
- [Prerequisites](#prerequisites)
- [Local Setup](#local-setup)
- [Database Setup](#database-setup)
- [Production Deployment](#production-deployment)
- [Security Considerations](#security-considerations)
- [Monitoring & Maintenance](#monitoring--maintenance)

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (HTML/CSS/JS)                   │
│  - Login/Signup Pages                                        │
│  - Dashboard with File Upload                                │
│  - Analysis History                                          │
│  - User Profile                                              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   Backend (Flask + Python)                   │
│  - Authentication (Flask-Login)                              │
│  - REST API Endpoints                                        │
│  - AI Model Integration                                      │
│  - Session Management                                        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                  Database (SQLite/PostgreSQL)                │
│  - Users Table (authentication)                              │
│  - Analysis Table (history)                                  │
│  - Relationships & Indexes                                   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    AI Model (TensorFlow)                     │
│  - EfficientNetB4 Architecture (Optimized)                  │
│  - Transfer Learning with ImageNet Weights                   │
│  - Mixed Precision Training Support                          │
│  - Class Weight Balancing                                    │
│  - Image Preprocessing & Augmentation                        │
└─────────────────────────────────────────────────────────────┘
```

## ✅ Prerequisites

### Required Software
- Python 3.8 or higher (Python 3.10+ recommended)
- pip (Python package manager)
- Git
- Virtual environment tool

### For Training (Development)
- **GPU Recommended**: NVIDIA GPU with CUDA support (for faster training)
  - CUDA 11.2+ and cuDNN 8.1+ (for TensorFlow GPU support)
  - Minimum 8GB VRAM for EfficientNetB4
  - Can train on CPU but will be significantly slower
- Minimum 16GB RAM (32GB recommended for large datasets)
- 10GB+ free disk space (for model files and datasets)

### For Production
- PostgreSQL 12+ (recommended over SQLite)
- Nginx or Apache (web server)
- Gunicorn or uWSGI (WSGI server)
- SSL Certificate (Let's Encrypt)
- Domain name
- Minimum 4GB RAM (8GB+ recommended for model inference)
- GPU optional but recommended for faster predictions

## 🔧 Local Setup

### 1. Clone Repository
```bash
git clone <your-repo-url>
cd lung-cancer-detection
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Train the Model (if not already trained)

**Important**: Training requires significant computational resources. For best results, use a GPU-enabled environment.

```bash
python train.py
```

**Training Features:**
- Two-phase training (frozen base + fine-tuning)
- Automatic class weight calculation for imbalanced datasets
- Mixed precision training (if GPU supports it)
- Comprehensive metrics (Accuracy, Precision, Recall, F1-Score)
- TensorBoard integration for real-time monitoring

**Training Outputs:**
- `lung_cancer_model.keras` (best trained model)
- `class_labels.json` (class mappings)
- `training_log.csv` (detailed training metrics)
- `training_history.png` (visualization of training progress)
- `./logs/` (TensorBoard logs - view with `tensorboard --logdir=./logs`)

**Monitor Training:**
```bash
# In a separate terminal
tensorboard --logdir=./logs
# Access at http://localhost:6006
```

**Training Tips:**
- If out of memory: Reduce `BATCH_SIZE` in `train.py` (try 16 or 8)
- For faster training: Enable GPU support in TensorFlow
- Training time: ~2-4 hours on GPU, ~8-12 hours on CPU (depending on dataset size)

### 5. Run Development Server
```bash
python app.py
```
Access at: http://localhost:5000

## 💾 Database Setup

### SQLite (Development)
SQLite is used by default. Database file: `lung_cancer_detection.db`

**Advantages:**
- No setup required
- Perfect for development
- Portable

**Limitations:**
- Not suitable for high traffic
- Limited concurrent writes

### PostgreSQL (Production Recommended)

#### Install PostgreSQL
```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# Windows
# Download from: https://www.postgresql.org/download/windows/

# Mac
brew install postgresql
```

#### Create Database
```bash
sudo -u postgres psql
CREATE DATABASE lung_cancer_db;
CREATE USER lung_cancer_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE lung_cancer_db TO lung_cancer_user;
\q
```

#### Update app.py
```python
# Replace SQLite URI with PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://lung_cancer_user:your_secure_password@localhost/lung_cancer_db'
```

#### Install PostgreSQL Driver
```bash
pip install psycopg2-binary
```

### Database Migrations
```python
# In Python shell
from app import app, db
with app.app_context():
    db.create_all()
```

## 🌐 Production Deployment

### Option 1: Deploy on Linux Server (Ubuntu)

#### 1. Update System
```bash
sudo apt-get update
sudo apt-get upgrade
```

#### 2. Install Dependencies
```bash
sudo apt-get install python3-pip python3-venv nginx postgresql
```

#### 3. Setup Application
```bash
cd /var/www/
git clone <your-repo-url> lung-cancer-detection
cd lung-cancer-detection
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

#### 4. Configure Gunicorn
Create `gunicorn_config.py`:
```python
bind = "127.0.0.1:8000"
workers = 2  # Reduced for TensorFlow model memory usage
worker_class = "sync"
timeout = 300  # Increased for model inference
keepalive = 5
max_requests = 1000
max_requests_jitter = 50
accesslog = "/var/log/gunicorn/access.log"
errorlog = "/var/log/gunicorn/error.log"
loglevel = "info"
preload_app = True  # Preload app for better performance
```

**Note**: Reduce workers if experiencing memory issues. Each worker loads the model into memory.

#### 5. Create Systemd Service
Create `/etc/systemd/system/lung-cancer.service`:
```ini
[Unit]
Description=Lung Cancer Detection Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/lung-cancer-detection
Environment="PATH=/var/www/lung-cancer-detection/venv/bin"
ExecStart=/var/www/lung-cancer-detection/venv/bin/gunicorn -c gunicorn_config.py app:app

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl start lung-cancer
sudo systemctl enable lung-cancer
sudo systemctl status lung-cancer
```

#### 6. Configure Nginx
Create `/etc/nginx/sites-available/lung-cancer`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 16M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/lung-cancer-detection/static;
        expires 30d;
    }

    location /uploads {
        alias /var/www/lung-cancer-detection/uploads;
        expires 7d;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/lung-cancer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 7. Setup SSL with Let's Encrypt
```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### Option 2: Deploy on Heroku

#### 1. Create Procfile
```
web: gunicorn app:app
```

#### 2. Create runtime.txt
```
python-3.10.12
```

#### 3. Update requirements.txt
Add:
```
gunicorn
psycopg2-binary
```

#### 4. Deploy
```bash
heroku login
heroku create your-app-name
heroku addons:create heroku-postgresql:hobby-dev
git push heroku main
heroku run python -c "from app import app, db; app.app_context().push(); db.create_all()"
heroku open
```

### Option 3: Deploy on AWS EC2

#### 1. Launch EC2 Instance
- Choose Ubuntu Server 22.04 LTS
- **For Training**: g4dn.xlarge or larger (GPU instance with NVIDIA T4)
- **For Inference Only**: t3.medium or larger (CPU instance)
- Configure security groups (ports 80, 443, 22)
- Minimum 20GB storage (for model files and dependencies)

#### 1a. Setup GPU Support (if using GPU instance)
```bash
# Install NVIDIA drivers and CUDA
sudo apt-get update
sudo apt-get install -y nvidia-driver-470
sudo reboot

# Verify GPU
nvidia-smi

# Install CUDA-enabled TensorFlow
pip install tensorflow[and-cuda]
```

#### 2. Connect and Setup
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

Follow the Linux Server deployment steps above.

#### 3. Setup RDS for Database (Optional)
- Create PostgreSQL RDS instance
- Update connection string in app.py
- Configure security groups

## 🔒 Security Considerations

### 1. Environment Variables
Create `.env` file:
```bash
SECRET_KEY=your-super-secret-key-here
DATABASE_URL=postgresql://user:pass@localhost/dbname
FLASK_ENV=production
```

Update app.py:
```python
import os
from dotenv import load_dotenv

load_dotenv()

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
```

### 2. Security Headers
Add to app.py:
```python
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response
```

### 3. Rate Limiting
```bash
pip install flask-limiter
```

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/predict', methods=['POST'])
@limiter.limit("10 per minute")
@login_required
def predict():
    # ... existing code
```

### 4. HTTPS Only
In production, force HTTPS:
```python
from flask_talisman import Talisman

if not app.debug:
    Talisman(app, content_security_policy=None)
```

### 5. Input Validation
- Validate file types and sizes
- Sanitize user inputs
- Use parameterized queries (SQLAlchemy handles this)

## 📊 Monitoring & Maintenance

### 1. Logging
Setup proper logging:
```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/app.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('Application startup')
```

### 2. Database Backups
```bash
# PostgreSQL backup
pg_dump lung_cancer_db > backup_$(date +%Y%m%d).sql

# Automated daily backups
crontab -e
0 2 * * * pg_dump lung_cancer_db > /backups/backup_$(date +\%Y\%m\%d).sql
```

### 3. Model Updates
To update the model:
```bash
# Train new model (on development/staging server)
python train.py

# Verify new model performance
# Check training_history.png and training_log.csv

# Backup old model and files
mkdir -p backups/$(date +%Y%m%d)
cp lung_cancer_model.keras backups/$(date +%Y%m%d)/
cp class_labels.json backups/$(date +%Y%m%d)/

# Deploy new model to production
# Copy files to production server
scp lung_cancer_model.keras production-server:/var/www/lung-cancer-detection/
scp class_labels.json production-server:/var/www/lung-cancer-detection/

# Restart application
sudo systemctl restart lung-cancer

# Verify model loaded correctly
curl http://localhost:8000/api/status
```

**Model Versioning Best Practices:**
- Keep backups of all model versions
- Test new models on staging before production
- Monitor prediction accuracy after deployment
- Rollback plan if new model performs worse

### 4. Performance Monitoring
- Use tools like New Relic, Datadog, or Prometheus
- Monitor CPU, memory, disk usage
- Track API response times
- Monitor database query performance

### 5. Health Checks
Add health check endpoint:
```python
@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'database': 'connected'
    })
```

## 🔄 Continuous Deployment

### GitHub Actions Example
Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Deploy to server
      uses: appleboy/ssh-action@master
      with:
        host: ${{ secrets.HOST }}
        username: ${{ secrets.USERNAME }}
        key: ${{ secrets.SSH_KEY }}
        script: |
          cd /var/www/lung-cancer-detection
          git pull
          source venv/bin/activate
          pip install -r requirements.txt
          sudo systemctl restart lung-cancer
```

## 📝 Maintenance Checklist

### Daily
- [ ] Check application logs
- [ ] Monitor error rates
- [ ] Verify backup completion

### Weekly
- [ ] Review user feedback
- [ ] Check disk space
- [ ] Update dependencies (if needed)

### Monthly
- [ ] Security updates
- [ ] Performance optimization
- [ ] Database maintenance
- [ ] Review and archive old data

## 🆘 Troubleshooting

### Application won't start
```bash
# Check logs
sudo journalctl -u lung-cancer -n 50

# Check Gunicorn
sudo systemctl status lung-cancer

# Test manually
cd /var/www/lung-cancer-detection
source venv/bin/activate
python app.py
```

### Database connection errors
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -U lung_cancer_user -d lung_cancer_db -h localhost
```

### High memory usage
- Reduce Gunicorn workers (try 1-2 workers)
- Optimize model loading (use model caching)
- Add swap space
- Upgrade server
- Consider using TensorFlow Lite for mobile/edge deployment

### Model loading errors
```bash
# Check if model file exists
ls -lh lung_cancer_model.keras

# Verify model file integrity
python -c "import tensorflow as tf; tf.keras.models.load_model('lung_cancer_model.keras')"

# Check TensorFlow version compatibility
python -c "import tensorflow as tf; print(tf.__version__)"
```

### Training errors
```bash
# Check GPU availability
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"

# Verify dataset structure
ls -R "Sample/The IQ-OTHNCCD lung cancer dataset/"

# Check for memory issues
# Reduce BATCH_SIZE in train.py if OOM errors occur
```

### Frontend/UI issues
- Clear browser cache
- Check browser console for JavaScript errors
- Verify anime.js library is loading (check Network tab)
- Ensure static files are being served correctly

## 🎨 Frontend Features

### Enhanced UI with Anime.js
The application includes modern, animated UI components:
- Smooth page transitions
- Animated statistics counters
- Interactive file upload with drag-and-drop
- Real-time prediction animations
- Responsive design for mobile devices

### Static Files
Ensure static files are properly served:
```nginx
location /static {
    alias /var/www/lung-cancer-detection/static;
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

## 🔧 Advanced Configuration

### Environment Variables
Create `.env` file for production:
```bash
# Application
SECRET_KEY=your-super-secret-key-change-this-in-production
FLASK_ENV=production
FLASK_DEBUG=False

# Database
DATABASE_URL=postgresql://user:password@localhost/lung_cancer_db

# Model Configuration
MODEL_PATH=./lung_cancer_model.keras
CLASS_LABELS_PATH=./class_labels.json

# Upload Configuration
MAX_UPLOAD_SIZE=16777216  # 16MB in bytes
UPLOAD_FOLDER=./uploads

# Security
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
```

### Model Optimization
For production, consider optimizing the model:
```python
# Convert to TensorFlow Lite (smaller, faster)
import tensorflow as tf

model = tf.keras.models.load_model('lung_cancer_model.keras')
converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()
with open('lung_cancer_model.tflite', 'wb') as f:
    f.write(tflite_model)
```

### Caching Strategy
Implement model caching for better performance:
```python
# In app.py, use Flask-Caching
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@cache.cached(timeout=3600)
def load_model():
    # Model loading code
    pass
```

## 📊 Performance Optimization

### Database Optimization
```sql
-- Add indexes for better query performance
CREATE INDEX idx_analysis_user_id ON analysis(user_id);
CREATE INDEX idx_analysis_created_at ON analysis(created_at DESC);
CREATE INDEX idx_user_email ON "user"(email);
```

### Nginx Optimization
```nginx
# Add to nginx config
gzip on;
gzip_types text/plain text/css application/json application/javascript;
gzip_min_length 1000;

# Cache static assets
location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

### Gunicorn Tuning
For high-traffic deployments:
```python
# gunicorn_config.py
workers = 2  # Adjust based on CPU cores and memory
worker_connections = 1000
timeout = 300
keepalive = 5
max_requests = 1000
max_requests_jitter = 100
```

## 🧪 Testing

### Pre-deployment Checklist
- [ ] Model trained and validated
- [ ] All tests passing
- [ ] Database migrations completed
- [ ] Environment variables configured
- [ ] SSL certificate installed
- [ ] Backups configured
- [ ] Monitoring setup
- [ ] Load testing completed
- [ ] Security audit performed

### Health Check Endpoint
```python
@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'database': 'connected',
        'version': '2.0.0'
    }), 200
```

## 📞 Support

For issues or questions:
- Check logs first: `sudo journalctl -u lung-cancer -n 100`
- Review this documentation
- Check TensorBoard logs for training issues
- Review application logs in `/var/log/gunicorn/`
- Contact system administrator

## 📚 Additional Resources

- [TensorFlow Documentation](https://www.tensorflow.org/)
- [Flask Deployment Guide](https://flask.palletsprojects.com/en/latest/deploying/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

**Last Updated:** January 2025
**Version:** 2.0.0
**Model Version:** EfficientNetB4 with Enhanced Training
