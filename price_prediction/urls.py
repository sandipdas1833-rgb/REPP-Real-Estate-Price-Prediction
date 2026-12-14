from django.urls import path
from price_prediction import views
urlpatterns = [
    path("",views.home, name="home"),
    path('predict/', views.predict, name='predict'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('analysis/', views.analysis, name='analysis'),
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('my-predictions/', views.my_predictions, name='my_predictions'),
    path('privacy/', views.privacy, name='privacy'),
    path('download-pdf/', views.download_pdf, name='download_pdf'),
    path('compare-cost/', views.compare_cost, name='compare_cost'),


]
