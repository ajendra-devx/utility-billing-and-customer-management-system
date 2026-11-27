from django.urls import path
from . import views

urlpatterns = [

    # ================= HOME =================
    path('', views.home, name='home'),

    # ================= AUTH =================
    path('register/', views.register, name='register'),
    path('staff_login/', views.staff_login, name='staff_login'),
    path('user_login/', views.user_login, name='user_login'),
    path('admin_login/', views.admin_login, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),


    # ================= USER DASHBOARD =================
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),

    path('add_reading/', views.add_meter_reading, name='add_reading'),
    path('view_bills/', views.view_bills, name='view_bills'),
    path('pay/<int:bill_id>/', views.make_payment, name='make_payment'),

    path('payment_history/', views.payment_history, name='payment_history'),
    path('invoice/<int:bill_id>/', views.generate_invoice, name='generate_invoice'),
    path('my_connections/', views.my_connections, name='my_connections'),


    # ================= ADMIN DASHBOARD =================
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),


    # ================= ADMIN USERS =================
    path('admin_panel/users/', views.admin_view_users, name='admin_users'),


    # ================= ADMIN BILLS =================
    path('admin_panel/bills/', views.admin_view_bills, name='admin_bills'),
    path('admin_panel/generate_bill/', views.generate_bill, name='admin_generate_bill'),

    path('admin_panel/edit_bill/<int:bill_id>/', views.edit_bill, name='edit_bill'),
    path('admin_panel/delete_bill/<int:bill_id>/', views.delete_bill, name='delete_bill'),


    # ================= ADMIN TARIFF =================
    path('admin_panel/tariff/', views.admin_tariff, name='admin_tariff'),
    path('admin_panel/tariff/add/', views.add_tariff, name='add_tariff'),
    path('admin_panel/tariff/edit/<int:tariff_id>/', views.edit_tariff, name='edit_tariff'),
    path('admin_panel/tariff/delete/<int:tariff_id>/', views.delete_tariff, name='delete_tariff'),

    path('admin_panel/approve_user/<int:user_id>/', views.approve_user, name='approve_user'),
    path('admin_panel/reject_user/<int:user_id>/', views.reject_user, name='reject_user'),

    # STAFF
    path('staff_register/', views.staff_register, name='staff_register'),
    path('staff_dashboard/', views.staff_dashboard, name='staff_dashboard'),

    # ADMIN STAFF
    path('admin_panel/staff/', views.admin_view_staff, name='admin_staff'),
    path('admin_panel/approve_user/<int:user_id>/', views.approve_user, name='approve_user'),
    path('admin_panel/approve_staff/<int:staff_id>/', views.approve_staff, name='approve_staff'),

    # SEARCH
    path('search/', views.search, name='search'),

    # ================= USER COMPLAINTS =================
    path('add_complaint/', views.add_complaint, name='add_complaint'),
    path('my_complaints/', views.my_complaints, name='my_complaints'),


    # CONNECTIONS
    path('admin_panel/connections/', views.admin_connections, name='admin_connections'),

    # METER READINGS
    path('admin_panel/meter_readings/', views.admin_meter_readings, name='admin_meter_readings'),

    # COMPLAINTS
    path('admin_panel/complaints/', views.admin_complaints, name='admin_complaints'),
    path('admin_panel/update_complaint/<int:id>/', views.update_complaint, name='update_complaint'),

    # REPORTS
    path('admin_panel/reports/', views.admin_reports, name='admin_reports'),

    # OVERDUE BILLS
    path('admin_panel/overdue_bills/', views.overdue_bills, name='overdue_bills'),


    # ================= STAFF DASHBOARD =================

    path('staff_dashboard/', views.staff_dashboard, name='staff_dashboard'),

    # STAFF CUSTOMERS
    path('staff/customers/', views.staff_customers, name='staff_customers'),

    # STAFF CONNECTIONS
    path('staff/connections/', views.staff_connections, name='staff_connections'),

    # STAFF METER READINGS
    path('staff/meter_readings/', views.staff_meter_readings, name='staff_meter_readings'),

    # STAFF COMPLAINTS
    path('staff/complaints/', views.staff_complaints, name='staff_complaints'),
    path('staff/update_complaint/<int:id>/', views.staff_update_complaint, name='staff_update_complaint'),

    # STAFF PENDING BILLS
    path('staff/pending_bills/', views.staff_pending_bills, name='staff_pending_bills'),

    # STAFF PAYMENTS
    path('staff/payments/', views.staff_payments, name='staff_payments'),

    # STAFF TARIFFS (VIEW ONLY)
    path('staff/tariffs/', views.staff_tariffs, name='staff_tariffs'),

    path("staff/generate_bill/", views.generate_bill, name="staff_generate_bill"),

    path("admin_panel/staff/approve/<int:staff_id>/", views.approve_staff, name="approve_staff"),

    path("admin_panel/staff/reject/<int:staff_id>/", views.reject_staff, name="reject_staff"),

    path("admin_panel/assign_area/<int:staff_id>/", views.assign_area, name="assign_area"),

    
    path("admin_panel/block_user/<int:user_id>/", views.block_user, name="block_user"),
    path("admin_panel/activate_user/<int:user_id>/", views.activate_user, name="activate_user"),
    path("admin_panel/delete_user/<int:user_id>/", views.delete_user, name="delete_user"),

]