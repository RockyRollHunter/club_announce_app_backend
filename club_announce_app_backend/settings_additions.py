# ============================================================
# THÊM VÀO settings.py — thay thế hoặc cập nhật các dòng tương ứng
# ============================================================

import os

# --- 1. SECRET KEY --- đọc từ env var, fallback cho local dev
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'your-local-dev-secret-key-here')

# --- 2. DEBUG --- tắt trên production
DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# --- 3. ALLOWED_HOSTS ---
ALLOWED_HOSTS = [
    '127.0.0.1',
    'localhost',
    '.onrender.com',          # tất cả subdomain của Render
]

# --- 4. INSTALLED_APPS --- đảm bảo có đủ các dòng này ---
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'events',                 # app của bạn — đổi nếu tên khác
]

# --- 5. MIDDLEWARE --- thêm corsheaders VÀ whitenoise ---
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',      # phải đứng ĐẦU TIÊN
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # sau SecurityMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# --- 6. CORS --- cho phép Flutter frontend gọi API ---
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    # Sau khi deploy GitHub Pages, thêm URL vào đây:
    # "https://yourusername.github.io",
]

# Tạm thời cho phép tất cả trong lúc test (xoá sau khi xong)
# CORS_ALLOW_ALL_ORIGINS = True

# --- 7. STATIC FILES --- whitenoise phục vụ file tĩnh ---
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# --- 8. DATABASE --- SQLite cho prototype (giữ nguyên) ---
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    }
}
