
from django.contrib import admin
from django.urls import path
import crowd.views as views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home ,name='home'),
    path('campagne/<int:all_id>', views.campagne,name='campagne'),
    path('creerCampagne/', views.creerCampagne ,name='creerCampagne'),
    path('payement/', views.payement,name='payement'),
    path('tableauDord/', views.tableauDord ,name='tableauDord'),
    path('admin_user', views.admin_user ,name='admin_user'),
    path('login/', views.Login ,name='login'),
    path('inscrire/', views.inscrire ,name='inscrire'),
    path('tout/', views.Tout ,name='tout'),
    path('blocked/<int:users_id>/', views.block_user, name='block_user'),
    path('unblock/<int:users_id>/', views.unblock_user, name='unblock_user'),
    path('infoblock/', views.blocInfo, name='blocked_user_page'),
    path('delete/<int:campagnes_id>/', views.delete, name='delete'),
    path('delete_user/<int:campagne_id>/', views.delete_user, name='delete_user'),
    path('edite/<int:campagnes_id>/', views.Modifier, name='modifier'),
    path('logout/', views.Deconnexion, name='logout'),
    path('admin/', admin.site.urls),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
