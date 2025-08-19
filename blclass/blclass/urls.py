# urls.py
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView  # <— tambahkan ini
from rest_framework.routers import DefaultRouter
from courses.views import CourseViewSet, EnrollView, MyEnrollmentsView
from accounts.views import RegisterView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

router = DefaultRouter()
router.register(r'classes', CourseViewSet, basename='class')

urlpatterns = [
    # 1) Root langsung ke halaman login DRF
    path('', RedirectView.as_view(url='/api-auth/login/', permanent=False)),

    # 2) Admin & auth (browsable API login)
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls')),  # tombol Login di browsable API

    # 3) Auth JWT & register
    path('api/register/', RegisterView.as_view(), name='register'),
    path('api/login/', TokenObtainPairView.as_view(), name='login'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # 4) Endpoint bisnis non-router
    path('api/enroll/', EnrollView.as_view(), name='enroll'),
    path('api/my-enrollments/', MyEnrollmentsView.as_view(), name='my_enrollments'),

    # 5) Endpoint CRUD via router
    path('api/', include(router.urls)),
]
