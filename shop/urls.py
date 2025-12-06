from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from django.contrib.auth.views import (
    PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
)

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path("login/", views.login_view, name="login"),
    path('logout/', views.logout_view, name='logout'),
    path("signup/", views.signup_view, name="signup"),
    path('household-items/', views.category_view, {'category': 'Household Items'}, name='household_items'),
    path('vehicles/', views.category_view, {'category': 'Vehicles'}, name='vehicles'),
    path('furniture/', views.category_view, {'category': 'Furniture'}, name='furniture'),
    path('clothing/', views.category_view, {'category': 'Clothing'}, name='clothing'),
    path('books/', views.category_view, {'category': 'Books'}, name='books'),
    path('electronics/', views.category_view, {'category': 'Electronics'}, name='electronics'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('order/', views.order_view, name='order'),
    path('product/<int:product_id>/', views.product_details_view, name='product_details_view'),
    path('update-cart/<int:item_id>/', views.update_cart, name='update_cart'),
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/seller/', views.seller_dashboard, name='seller_dashboard'),
    path('dashboard/seller/upload/', views.product_upload, name='product_upload'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('dashboard/admin/edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('password_reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password_reset_done/', PasswordResetDoneView.as_view(template_name='shop/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', views.CustomPasswordResetConfirmView.as_view(template_name='shop/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', PasswordResetCompleteView.as_view(template_name='shop/password_reset_complete.html'), name='password_reset_complete'),
    path('product/<int:product_id>/edit/', views.edit_product, name='edit_product'),
    path('product/<int:product_id>/delete/', views.delete_product, name='delete_product'),
    path('order/<int:order_id>/update-status/', views.update_order_status, name='update_order_status'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('checkout_view/', views.checkout_view, name='checkout_view'),


    path('search/', views.search_view, name='search'), 
    path('review/respond/<int:review_id>/', views.respond_to_review, name='respond_to_review'),
    path('review/delete/<int:review_id>/', views.delete_review, name='delete_review'),
    path('review/leave/<int:product_id>/', views.leave_review, name='leave_review'),

    path('submit-review/', views.submit_review, name='submit_review'),
    path('simple-password-reset/', views.simple_password_reset, name='simple_password_reset'),
    path('sales-data-api/', views.sales_data_api, name='sales_data_api'),
    path('upload-kb/', views.upload_knowledge_base, name='upload_kb'),

    path('credit-debit-payment-page/<int:order_id>/', views.dummy_payment_page, name="dummy-payment-page"),

    # keyword pair 
    path('manage-keyword/', views.keyword_list, name='keyword_list'),
    path('manage-keyword/create/', views.keyword_create, name='keyword_create'),
    path('manage-keyword/update/<int:pk>/', views.keyword_update, name='keyword_update'),
    path('manage-keyword/delete/<int:pk>/', views.keyword_delete, name='keyword_delete'),
    path('manage-keyword/import/', views.import_data, name='import_data'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
