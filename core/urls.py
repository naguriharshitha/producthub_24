from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('add-user/', views.add_user, name='add_user'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('edit-user/<int:user_id>/', views.edit_user, name='edit_user'),
    path('sales-dashboard/', views.sales_dashboard, name='sales_dashboard'),
    path('procurement-dashboard/', views.procurement_dashboard, name='procurement_dashboard'),
    path('finance-dashboard/', views.finance_dashboard, name='finance_dashboard'),
    path('management-dashboard/', views.management_dashboard, name='management_dashboard'),
    path('new-sales/', views.new_sales, name='new_sales'),
    path('start-call/', views.start_call, name='start_call'),
    path('chat/', views.chat_view, name='chat'),
    path('save-response/', views.save_response, name='save_response'),
    path('generate-quote/<int:call_id>/', views.generate_quote, name='generate_quote'),
    path('quotes/', views.recent_quotes, name='recent_quotes'),
    path('inventory/', views.inventory, name='inventory'),
    path('current-stock/', views.current_stock, name='current_stock'),
    path('items-ordered/', views.items_ordered, name='items_ordered'),
    path('product-catalog/', views.product_catalog, name='product_catalog'),
]