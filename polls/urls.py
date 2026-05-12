from django.urls import path
from . import views


app_name = 'polls'
urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('search/', views.search, name='search'),
    path('system_info/', views.system_info, name='system_info'),
    path('create/', views.poll_create, name='create'),
    path('<int:pk>/edit/', views.poll_edit, name='edit'),
    path('<int:question_id>/vote_by_url/<int:choice_id>/', views.vote_by_url, name='vote_by_url'),
    path('<int:pk>/', views.DetailView.as_view(), name='detail'),
    path('<int:pk>/results/', views.ResultsView.as_view(), name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),
]
