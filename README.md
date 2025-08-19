
API sederhana untuk mengelola **User**, **Class (Course)**, dan **Enrollment**.

> Dibuat dengan **Django 5.2** + **Django REST Framework** + **JWT (SimpleJWT)**.  
> Browsable API mendukung **login via session** (untuk dev) dari `/api-auth/login/`.

---

## Fitur
- **User**: registrasi (`POST /api/register/`), login JWT (`POST /api/login/`).
- **Class (Course)**: CRUD penuh via router (`/api/classes/`).
- **Enrollment**: daftar ke kelas (`POST /api/enroll/`), lihat enroll milik user login (`GET /api/my-enrollments/`).

---

## Arsitektur Singkat
- **Model inti**: `Course`, `Enrollment` (relasi User ↔ Enrollment ↔ Course).
- **Autentikasi**: 
  - **JWT** (untuk aplikasi/klien).
  - **SessionAuthentication** (dev only) agar bisa login dari browser di `/api-auth/login/`.
- **Routing**:
  - Router DRF di bawah `/api/` untuk resource CRUD.
  - Endpoint otentikasi & utility di luar router.

---

## Persiapan & Menjalankan

### 1) Clone & buat virtual env
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt  # jika ada
# atau:
pip install Django djangorestframework djangorestframework-simplejwt django-filter
```

### 2) Migrasi DB & (opsional) superuser
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser  # opsional untuk akses /admin
```

### 3) Jalankan
```bash
python manage.py runserver
```

### 4) Login lewat browser (dev-friendly)
Buka: `http://127.0.0.1:8000/api-auth/login/` → masukkan username/password akunmu.  
Setelah login, kamu bisa mencoba endpoint yang butuh autentikasi langsung di **Browsable API**.

> ⚠️ **Catatan:** Untuk bisa login, **user harus register terlebih dahulu** melalui `/api/register/`.  
> Atau, admin bisa membuat akun manual lewat `createsuperuser` atau halaman `/admin/`.

---

## Endpoint Utama

### Auth
- **Register (wajib sebelum login)** — `POST /api/register/`
  ```json
  { "username": "alice", "email": "a@ex.com", "password": "password123" }
  ```

- **Login (JWT)** — `POST /api/login/`
  ```json
  { "username": "alice", "password": "password123" }
  ```
  Respon:
  ```json
  { "refresh": "<...>", "access": "<...>" }
  ```

- **Refresh Token** — `POST /api/token/refresh/`
  ```json
  { "refresh": "<refresh_token>" }
  ```

### Class (Course) — CRUD via Router
Base path: `/api/classes/`

- **List** — `GET /api/classes/`
- **Create** — `POST /api/classes/`
  ```json
  { "title": "Django REST API", "description": "pemula" }
  ```
- **Detail** — `GET /api/classes/{id}/`
- **Update** — `PUT/PATCH /api/classes/{id}/`
- **Delete** — `DELETE /api/classes/{id}/`

### Enrollment
- **Daftar ke kelas** — `POST /api/enroll/`
  - Jika **login (session/JWT)**: user otomatis terdeteksi dari request.
  - Jika **tidak login**: request akan gagal, karena sistem membutuhkan `User` yang valid.
  ```json
  { "course": 1 }
  ```

- **Lihat enroll milik user login** — `GET /api/my-enrollments/`
  - Jika **tidak login**: mengembalikan daftar kosong `[]`.

---

## Testing dari Browser (tanpa extension)
1. **Register user dulu** di `/api/register/`.
2. Login di **`/api-auth/login/`** pakai username/password yang barusan dibuat.
3. Buka endpoint lain (mis. `POST /api/enroll/`) dari **Browsable API**.  
   Session cookie akan dikirim otomatis, jadi tidak perlu ModHeader.

## Testing dengan JWT (Postman / curl)
```bash
# 1) Register user (sekali saja)
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"a@ex.com","password":"password123"}' \
  http://127.0.0.1:8000/api/register/

# 2) Ambil token
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"password123"}' \
  http://127.0.0.1:8000/api/login/

# 3) Simpan access=<ACCESS_TOKEN>, lalu:
curl -H "Authorization: Bearer <ACCESS_TOKEN>" http://127.0.0.1:8000/api/my-enrollments/

# 4) Enroll ke kelas id=1
curl -X POST -H "Authorization: Bearer <ACCESS_TOKEN>" -H "Content-Type: application/json" \
  -d '{"course":1}' http://127.0.0.1:8000/api/enroll/
```

---

## Konfigurasi Penting

### `settings.py` (ringkas)
- Mengaktifkan **JWT** + **SessionAuthentication** untuk dev:
  ```python
  REST_FRAMEWORK = {
      'DEFAULT_AUTHENTICATION_CLASSES': (
          'rest_framework_simplejwt.authentication.JWTAuthentication',
          'rest_framework.authentication.SessionAuthentication',
      ),
      'DEFAULT_PERMISSION_CLASSES': (
          'rest_framework.permissions.AllowAny',
      ),
  }
  ```

### `urls.py`
- Router di `/api/`, auth endpoint, dan browsable API login:
  ```python
  router = DefaultRouter()
  router.register(r'classes', CourseViewSet, basename='class')

  urlpatterns = [
      path('admin/', admin.site.urls),
      path('api/register/', RegisterView.as_view()),
      path('api/login/', TokenObtainPairView.as_view()),
      path('api/token/refresh/', TokenRefreshView.as_view()),
      path('api/enroll/', EnrollView.as_view()),
      path('api/my-enrollments/', MyEnrollmentsView.as_view()),
      path('api-auth/', include('rest_framework.urls')),
      path('api/', include(router.urls)),
  ]
  ```

### Model
- `Course(title, description, created_at, updated_at)`
- `Enrollment(user -> User, course -> Course, created_at)` dengan `unique_together` mencegah double daftar.

---

## Mode Keamanan (opsional)
- **Mode Aman (disarankan)**: Wajib login untuk `POST /api/enroll/` dan `GET /api/my-enrollments/`.
- **Mode Demo (terbuka)**: Jika ingin mengizinkan request anonim ke `/api/enroll/`, hapus auto-binding user dan izinkan field `user` di serializer. *Tidak disarankan untuk produksi.*

---

## Troubleshooting
- **401 Unauthorized**: belum login/token salah → register dulu → login → kirim header `Authorization: Bearer <token>`.
- **Cannot assign AnonymousUser** saat enroll: request dilakukan tanpa login, sementara server perlu user valid.
- **CSRF** di browsable API: gunakan tombol login bawaan DRF atau kirim header CSRF yang benar (saat POST dari browser tanpa session).

---

## Lisensi
Untuk keperluan assessment/pendidikan.
