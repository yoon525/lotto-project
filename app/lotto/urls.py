from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('buy/', views.buy_ticket, name='buy_ticket'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('check-winning/', views.check_winning, name='check_winning'),
    path('result/<int:draw_number>/', views.draw_result, name='draw_result'),

    # 관리자
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/create-draw/', views.admin_create_draw, name='admin_create_draw'),
    path('admin-panel/draw/<int:draw_id>/', views.admin_draw, name='admin_draw'),
    path('admin-panel/sales/', views.admin_sales, name='admin_sales'),
    path('admin-panel/winners/', views.admin_winners, name='admin_winners'),
]