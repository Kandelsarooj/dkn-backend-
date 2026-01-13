from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from backend_app.views import (
    UserViewSet, ProjectViewSet, AssetViewSet, 
    CommentViewSet
)

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'projects', ProjectViewSet)
router.register(r'assets', AssetViewSet)
router.register(r'comments', CommentViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/auth/login/', UserViewSet.as_view({'post': 'login_mock'})),
]
