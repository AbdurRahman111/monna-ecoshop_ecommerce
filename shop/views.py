from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from django.db import models
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Product, Order, Review, KeywordPair
from .forms import ProductForm, SignupForm, CustomSetPasswordForm
from django.contrib.auth.views import PasswordResetView, PasswordResetConfirmView
from django.urls import reverse_lazy, reverse
from django.db import transaction
import logging 
import datetime 
from django.db.models import Q, Value, CharField
from django.db.models.functions import Concat
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from functools import reduce
import datetime
from django.utils import timezone
from .forms import KnowledgeBaseUploadForm
from .models import KnowledgeBaseEntry
import operator
import re
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Q, Count, Avg

from django.utils import timezone
from django.db.models import ExpressionWrapper, BooleanField, Q
from datetime import timedelta

from django.db.models import Q, Value, CharField
from django.db.models.functions import Concat
from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Product, Review


from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from .models import KeywordPair
import pandas as pd
import os
from django.conf import settings
from django.contrib import messages


from django.db.models import (
    Q, Avg, Count, FloatField, IntegerField, 
    Value, CharField, Subquery, OuterRef
)
from django.db.models.functions import Concat, Coalesce

def product_list(request):
    products = Product.objects.all()
    return render(request, 'shop/product_list.html', {'products': products})

def home(request):
    categories = Product.objects.values_list('category', flat=True).distinct()
    
    if not categories:
        categories = ['Home Items', 'Automobiles', 'Furniture', 'Clothing', 'Books', 'Electronics']
    
    seller_ratings = {}
    seller_review_counts = {}
    
    sellers = User.objects.filter(products__isnull=False).distinct()
    
    for seller in sellers:
        seller_reviews = Review.objects.filter(product__seller=seller)
        avg_rating = seller_reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0
        seller_ratings[seller.id] = round(avg_rating, 1)
        seller_review_counts[seller.id] = seller_reviews.count()
    
    all_category_products = []
    for category in categories:
        products = list(Product.objects.filter(category=category).order_by('-id')[:4])
        
        for product in products:
            seller_id = product.seller.id
            product.seller_rating = seller_ratings.get(seller_id, 0)
            product.seller_review_count = seller_review_counts.get(seller_id, 0)
            
        all_category_products.extend(products)
    
    return render(request, 'shop/home.html', {
        'categories': categories,
        'all_category_products': all_category_products
    })

class LoginForm(forms.Form):
    email = forms.EmailField(label="Email", max_length=255, widget=forms.EmailInput(attrs={"class": "form-control"}))
    password = forms.CharField(label="Password", max_length=128, widget=forms.PasswordInput(attrs={"class": "form-control"}))

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
             
            user = authenticate(request, username=email, password=password)
            
            if user is None:
                try:
                    user_obj = User.objects.get(email=email)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None
                    
            if user is not None:
                login(request, user)
                return redirect("home") 
            else:
                messages.error(request, "Invalid email or password.")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = LoginForm() 
    
    return render(request, "shop/login.html", {"form": form})

def logout_view(request):
    """
    Log out the current user and redirect to the home page.
    """
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('login')

logger = logging.getLogger(__name__)

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'shop/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')

    def form_valid(self, form):
        logger.debug("Form is valid. Proceeding to set new password.")
        response = super().form_valid(form)
        messages.success(self.request, "Your password has been set successfully. You can now log in with the new password.")
        return response

    def form_invalid(self, form):
        logger.debug(f"Form is invalid. Errors: {form.errors}")
        messages.error(self.request, "Please correct the errors below.")
        return super().form_invalid(form)
 
def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully! Please log in.")
            return redirect("login")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SignupForm()
    return render(request, "shop/signup.html", {"form": form})



# def category_view(request, category):
#     products_query = Product.objects.filter(category=category)

#     # Filters from GET
#     min_quantity = request.GET.get('min_quantity')
#     max_quantity = request.GET.get('max_quantity')
#     min_price = request.GET.get('min_price')
#     max_price = request.GET.get('max_price')
#     condition = request.GET.get('condition')
#     seller = request.GET.get('seller')
#     min_rating = request.GET.get('min_rating')

#     # Apply quantity filters
#     if min_quantity and min_quantity.strip().isdigit():
#         products_query = products_query.filter(quantity__gte=int(min_quantity))
#     if max_quantity and max_quantity.strip().isdigit():
#         products_query = products_query.filter(quantity__lte=int(max_quantity))

#     # Apply price filters
#     if min_price:
#         try:
#             products_query = products_query.filter(price__gte=float(min_price))
#         except ValueError:
#             pass
#     if max_price:
#         try:
#             products_query = products_query.filter(price__lte=float(max_price))
#         except ValueError:
#             pass

#     # Apply condition filter
#     if condition and condition in ['new', 'used', 'old']:
#         products_query = products_query.filter(condition=condition)

#     # Enhanced seller name filtering
#     if seller and seller.strip():
#         products_query = products_query.annotate(
#             seller_full_name=Concat(
#                 'seller__first_name', Value(' '), 'seller__last_name',
#                 output_field=CharField()
#             )
#         ).filter(
#             Q(seller__username__icontains=seller) |
#             Q(seller__first_name__icontains=seller) |
#             Q(seller__last_name__icontains=seller) |
#             Q(seller_full_name__icontains=seller)
#         )

#     # Get seller ratings
#     seller_ratings = {}
#     seller_review_counts = {}
#     seller_ids = products_query.values_list('seller_id', flat=True).distinct()

#     for seller_id in seller_ids:
#         reviews = Review.objects.filter(product__seller_id=seller_id)
#         avg = reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0
#         seller_ratings[seller_id] = round(avg, 1)
#         seller_review_counts[seller_id] = reviews.count()

#     # Convert QuerySet to list to annotate each product
#     products = list(products_query)

#     # Filter products by min_rating
#     if min_rating and min_rating.isdigit():
#         products = [
#             p for p in products
#             if seller_ratings.get(p.seller_id, 0) >= int(min_rating)
#         ]

#     # Annotate rating/review info
#     for product in products:
#         product.seller_rating = seller_ratings.get(product.seller_id, 0)
#         product.seller_review_count = seller_review_counts.get(product.seller_id, 0)

#     paginator = Paginator(products, 12)
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)

#     return render(request, 'shop/category.html', {
#         'category': category,
#         'page_obj': page_obj,
#     })


def category_view(request, category):
    products_query = Product.objects.filter(category=category).select_related('seller')

    # Basic filters (unchanged)
    min_quantity = request.GET.get('min_quantity')
    max_quantity = request.GET.get('max_quantity')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    condition = request.GET.get('condition')
    seller = request.GET.get('seller')
    min_rating = request.GET.get('min_rating')

    # Apply basic filters (unchanged)
    if min_quantity and min_quantity.strip().isdigit():
        products_query = products_query.filter(quantity__gte=int(min_quantity))
    if max_quantity and max_quantity.strip().isdigit():
        products_query = products_query.filter(quantity__lte=int(max_quantity))
    if min_price:
        try:
            products_query = products_query.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products_query = products_query.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if condition and condition in ['new', 'used', 'old']:
        products_query = products_query.filter(condition=condition)
    if seller and seller.strip():
        products_query = products_query.annotate(
            seller_full_name=Concat(
                'seller__first_name', Value(' '), 'seller__last_name',
                output_field=CharField()
            )
        ).filter(
            Q(seller__username__icontains=seller) |
            Q(seller__first_name__icontains=seller) |
            Q(seller__last_name__icontains=seller) |
            Q(seller_full_name__icontains=seller)
        )

    # UPDATED: Rating filter to show X.0 to X.9 when X+ is selected
    if min_rating and min_rating.isdigit():
        min_rating = int(min_rating)
        
        # First get all sellers who meet the rating criteria (between X.0 and X.9)
        qualified_sellers = (
            Review.objects
            .values('product__seller')
            .annotate(avg_rating=Avg('rating'))
            .filter(avg_rating__gte=min_rating, avg_rating__lt=min_rating+1)
            .values_list('product__seller', flat=True)
        )
        
        # Then filter products to only those from qualified sellers
        products_query = products_query.filter(seller__in=qualified_sellers)

    # Annotate each product with its seller's rating info
    products_query = products_query.annotate(
        seller_avg_rating=Coalesce(
            Subquery(
                Review.objects.filter(product__seller=OuterRef('seller'))
                .values('product__seller')
                .annotate(avg=Avg('rating'))
                .values('avg')[:1]
            ),
            Value(0, output_field=FloatField())
        ),
        seller_review_count=Coalesce(
            Subquery(
                Review.objects.filter(product__seller=OuterRef('seller'))
                .values('product__seller')
                .annotate(count=Count('id'))
                .values('count')[:1]
            ),
            Value(0, output_field=IntegerField())
        )
    )

    # Pagination
    paginator = Paginator(products_query, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'shop/category.html', {
        'category': category,
        'page_obj': page_obj,
    })



def cart_view(request):
    cart_items = []

    if not request.user.is_authenticated:
        # Guest user cart stored in session
        session_cart = request.session.get('cart_items', {})

        if isinstance(session_cart, dict):
            for product_id, quantity in session_cart.items():
                try:
                    product = Product.objects.get(id=int(product_id))
                    cart_items.append({
                        'id': product.id,
                        'name': product.title,
                        'quantity': quantity,
                        'price': getattr(product, 'price', 0),
                        'image_url': product.image.url if product.image else None
                    })
                except Product.DoesNotExist:
                    continue
    else:
        # Authenticated user
        orders = Order.objects.filter(user=request.user, status='Pending')

        for order in orders:
            if order.product and order.product.id:
                cart_items.append({
                    'id': order.product.id,
                    'name': order.product.title,
                    'quantity': order.quantity,
                    'price': order.total_price / order.quantity if order.quantity else 0,
                    'image_url': order.product.image.url if order.product.image else None,
                    'order_id': order.id
                })

    # Filter out items without a valid id as final safety net
    cart_items = [item for item in cart_items if item.get('id')]

    cart_total = sum(item['quantity'] * item['price'] for item in cart_items)

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'cart_total': cart_total
    })


from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import Order
#from .utils import send_order_confirmation_email  # adjust this import as needed

@login_required
def checkout_view(request):
    """
    Handle checkout process with complete stock verification.
    """
    if not request.user.is_authenticated:
        messages.warning(request, "Please log in to proceed to checkout.")
        return redirect('login')

    cart_items = []
    cart_total = 0
    has_stock_issues = False

    orders = Order.objects.filter(
        user=request.user,
        status='Pending'
    ).select_related('product')

    if not orders.exists():
        messages.warning(request, "Your cart is empty. Please add items before checkout.")
        return redirect('cart')

    for order in orders:
        product = order.product

        if order.quantity > product.quantity:
            has_stock_issues = True

        item_price = product.price
        item_total = order.quantity * item_price

        cart_items.append({
            'id': order.id,
            'name': product.title,
            'quantity': order.quantity,
            'price': float(item_price),
            'total': float(item_total),
            'image_url': product.image.url if product.image else None,
            'product': product
        })

    cart_total = sum(item['total'] for item in cart_items)

    if request.method == "POST":
        delivery_address = request.POST.get('delivery_address')
        payment_method = request.POST.get('payment_method', 'COD')  # 🟢 Grab payment method from form

        if not delivery_address:
            messages.error(request, "Please select a delivery address.")
            return render(request, 'shop/checkout.html', {
                'cart_items': cart_items,
                'cart_total': cart_total,
                'has_stock_issues': has_stock_issues
            })

        stock_issues = False
        for order in orders:
            if order.quantity > order.product.quantity:
                stock_issues = True
                messages.error(
                    request,
                    f"Cannot complete order: '{order.product.title}' has only {order.product.quantity} items in stock."
                )

        if stock_issues:
            return render(request, 'shop/checkout.html', {
                'cart_items': cart_items,
                'cart_total': cart_total,
                'has_stock_issues': True
            })

        with transaction.atomic():
            first_order_id = orders.first().id
            updated_orders = []

            for order in orders:
                product = order.product
                product.quantity -= order.quantity
                product.save()

                order.status = 'Processing'
                order.delivery_address = delivery_address
                order.payment_method = payment_method
                order.save()
                updated_orders.append(order)

            messages.success(request, "Your order has been placed successfully!")

            if payment_method == 'DUMMY':
                return redirect('dummy-payment-page', order.id)

        return redirect('order_confirmation', order_id=first_order_id)

    return render(request, 'shop/checkout.html', {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'has_stock_issues': has_stock_issues
    })


def dummy_payment_page(request, order_id):
    try:
        get_order = Order.objects.get(id=order_id)
    except Exception as exc:
        print(exc)
        get_order = None

    context = {
        'get_order':get_order
    }
    return render(request, "payment/payment_page.html", context)


def can_user_review(order):
    if order.status == 'Complete':
        return True
    if order.delivered_at:
        return timezone.now() >= order.delivered_at + timedelta(days=7)
    return False

def order_view(request):
    if not request.user.is_authenticated:
        messages.warning(request, "Please log in to view your orders.")
        return redirect('login')
    
    orders = Order.objects.filter(
        user=request.user
    ).exclude(
        status='Pending'
    ).order_by('-created_at')
    
    formatted_orders = []
    for order in orders:
        formatted_orders.append({
            'order_id': order.id,
            'date': order.created_at,
            'total': order.total_price,
            'status': order.status,
            'product_name': order.product.title,
            'quantity': order.quantity,
            'product_id': order.product.id,
            'can_review': can_user_review(order)
        })
    
    return render(request, 'shop/order.html', {'orders': formatted_orders})


def order_confirmation(request, order_id):
    if not request.user.is_authenticated:
        messages.warning(request, "Please log in to view order confirmation.")
        return redirect('login')
    
    if order_id:
        try:
            order = Order.objects.get(id=order_id, user=request.user)
            
            order_time = order.created_at
            time_threshold = datetime.timedelta(minutes=1)
            
            # Adding select_related('product') to efficiently load product details
            related_orders = Order.objects.filter(
                user=request.user,
                status=order.status,
                created_at__gte=order_time - time_threshold,
                created_at__lte=order_time + time_threshold
            ).select_related('product').order_by('-created_at')
            
            order_items = list(related_orders)
        except Order.DoesNotExist:
            messages.error(request, "Order not found.")
            return redirect('order')
    else:
        # Also add select_related here
        order_items = Order.objects.filter(
            user=request.user, 
            status__in=['Placed', 'Processing']
        ).select_related('product').order_by('-created_at')[:5]
        
        if not order_items:
            messages.error(request, "No recent orders found.")
            return redirect('order')
    
    total_amount = sum(order.total_price for order in order_items)
    
    # Get the delivery address - all related orders will have the same address
    address = order_items[0].delivery_address if order_items and hasattr(order_items[0], 'delivery_address') else None
    
    context = {
        'order_items': order_items,
        'total_amount': total_amount,
        'address': address,
        'payment_method': 'Cash on Delivery',
        'order_date': order_items[0].created_at if order_items else None
    }
    
    return render(request, 'shop/order_confirmation.html', context)





# def product_details_view(request, product_id):
#     product = get_object_or_404(Product, id=product_id)
    
#     # Get all reviews for this product
#     product_reviews = Review.objects.filter(product=product).order_by('-created_at')
    
#     # Get all reviews for this seller (to display all seller reviews)
#     seller_reviews = Review.objects.filter(product__seller=product.seller).select_related('product', 'user').order_by('-created_at')
#     seller_avg_rating = seller_reviews.aggregate(
#         avg=models.Avg('rating')
#     )['avg'] or 0
#     seller_avg_rating = round(seller_avg_rating, 1)
    
#     # --- FREQUENTLY BOUGHT TOGETHER SECTION ---
#     # This section should focus on complementary items, not just what others purchased
#     frequently_bought = []
    
#     # Define complementary product categories based on the current product's category and title
#     complementary_pairs = {
#         'hanger': ['clips', 'laundry'],
#         'clips': ['hanger', 'laundry'],
#         'shoe': ['socks', 'cleaning'],
#         'shoes': ['socks', 'cleaning'],
#         'book': ['notebook', 'pen'],
#         'kettle': ['cup', 'tea', 'coffee'],
#         'bike': ['helmet', 'pump', 'lock'],
#         'bicycle': ['helmet', 'pump', 'lock'],
#         'chair': ['desk', 'cushion'],
#         'desk': ['chair', 'lamp'],
#         'lamp': ['bulb', 'desk'],
#         'pan': ['pot', 'utensil', 'spatula', 'ladle'],
#         'pot': ['pan', 'utensil', 'spatula', 'ladle'],
#         'ladle': ['pot', 'pan', 'kitchen'],
#         'shirt': ['pant', 'hanger'],
#         'pant': ['shirt', 'hanger'],
#         'pillow': ['sheet', 'bedsheet', 'blanket'],
#         'sheet': ['pillow', 'bedsheet', 'blanket'],
#         'blanket': ['pillow', 'sheet', 'bedsheet'],
#     }
    
#     # Check product title for matching keywords
#     title_lower = product.title.lower()
#     matching_keywords = []
    
#     for keyword in complementary_pairs.keys():
#         if keyword in title_lower:
#             matching_keywords.append(keyword)
    
#     # Find complementary products based on keyword matches
#     if matching_keywords:
#         for keyword in matching_keywords:
#             complementary_keywords = complementary_pairs.get(keyword, [])
            
#             # Search for products matching complementary keywords
#             for complementary_keyword in complementary_keywords:
#                 keyword_matches = Product.objects.filter(
#                     Q(title__icontains=complementary_keyword) | 
#                     Q(description__icontains=complementary_keyword) |
#                     Q(keywords__icontains=complementary_keyword)
#                 ).exclude(
#                     id=product_id
#                 ).exclude(
#                     id__in=[p.id for p in frequently_bought]
#                 ).order_by('?')[:2]
                
#                 frequently_bought.extend(list(keyword_matches))
                
#                 if len(frequently_bought) >= 4:
#                     break
            
#             if len(frequently_bought) >= 4:
#                 break
    
#     # If we still need more products, fall back to traditional "frequently bought together"
#     if len(frequently_bought) < 4:
#         users_who_bought = Order.objects.filter(
#             product=product, 
#             status='Complete'
#         ).values_list('user', flat=True).distinct()
        
#         if users_who_bought:
#             user_purchased = Product.objects.filter(
#                 orders__user__in=users_who_bought,
#                 orders__status='Complete'
#             ).exclude(
#                 id=product_id
#             ).exclude(
#                 id__in=[p.id for p in frequently_bought]
#             ).annotate(
#                 purchase_count=Count('orders')
#             ).order_by('-purchase_count').distinct()[:4-len(frequently_bought)]
            
#             frequently_bought.extend(list(user_purchased))
    
#     # If we still need more recommendations, add popular products from the same category
#     if len(frequently_bought) < 4:
#         popular_products = Product.objects.filter(
#             category=product.category
#         ).exclude(
#             id=product_id
#         ).exclude(
#             id__in=[p.id for p in frequently_bought]
#         ).annotate(
#             purchase_count=Count('orders', filter=Q(orders__status='Complete'))
#         ).order_by('-purchase_count').distinct()[:4-len(frequently_bought)]
        
#         frequently_bought.extend(list(popular_products))
    
#     # If we still need more, add random products from the same category
#     if len(frequently_bought) < 4:
#         random_category_products = Product.objects.filter(
#             category=product.category
#         ).exclude(
#             id=product_id
#         ).exclude(
#             id__in=[p.id for p in frequently_bought]
#         ).order_by('?')[:4-len(frequently_bought)]
        
#         frequently_bought.extend(list(random_category_products))
    
#     # --- SIMILAR ITEMS SECTION ---
#     # This should focus on items that are visually/functionally similar
#     # For example, if user is viewing a red motorcycle, show other red motorcycles
#     recommended = []
    
#     # Extract potential color and type from product title
#     title_words = title_lower.split()
    
#     # Common colors that might be in product titles
#     colors = ['red', 'blue', 'green', 'black', 'white', 'yellow', 'purple', 
#               'orange', 'brown', 'gray', 'grey', 'pink', 'silver', 'gold']
    
#     # Extract colors from the title
#     found_colors = [word for word in title_words if word in colors]
    
#     # Find products with similar colors first (if any colors found)
#     if found_colors:
#         color_filters = Q()
#         for color in found_colors:
#             color_filters |= Q(title__icontains=color)
        
#         color_matches = Product.objects.filter(
#             color_filters,
#             category=product.category
#         ).exclude(
#             id=product_id
#         ).order_by('?')[:2]
        
#         recommended.extend(list(color_matches))
    
#     # Find products with similar type/model within the category
#     # Extract main product type (usually the last word or two of the title)
#     product_type = title_words[-1] if title_words else ""
#     if len(title_words) > 1 and len(title_words[-1]) <= 3:  # If last word is short (like a model number)
#         product_type = f"{title_words[-2]} {title_words[-1]}"
    
#     # Also try checking a more specific type if available (like "mountain bike" vs just "bike")
#     specific_type = None
#     if len(title_words) >= 2:
#         specific_type = f"{title_words[-2]} {title_words[-1]}"
    
#     # Find products with similar specific type
#     if specific_type and len(recommended) < 4:
#         type_matches = Product.objects.filter(
#             title__icontains=specific_type,
#             category=product.category
#         ).exclude(
#             id=product_id
#         ).exclude(
#             id__in=[p.id for p in recommended]
#         ).order_by('?')[:2]
        
#         recommended.extend(list(type_matches))
    
#     # Find products with similar general type
#     if product_type and len(recommended) < 4:
#         type_matches = Product.objects.filter(
#             title__icontains=product_type,
#             category=product.category
#         ).exclude(
#             id=product_id
#         ).exclude(
#             id__in=[p.id for p in recommended]
#         ).order_by('?')[:2]
        
#         recommended.extend(list(type_matches))
    
#     # If keywords are available, use them to find similar products
#     if product.keywords and len(recommended) < 4:
#         keyword_list = [k.strip().lower() for k in product.keywords.split(',') if k.strip()]
        
#         if keyword_list:
#             keyword_filters = Q()
#             for keyword in keyword_list:
#                 if keyword:
#                     keyword_filters |= Q(keywords__icontains=keyword)
            
#             keyword_matches = Product.objects.filter(
#                 keyword_filters,
#                 category=product.category
#             ).exclude(
#                 id=product_id
#             ).exclude(
#                 id__in=[p.id for p in recommended]
#             ).order_by('?')[:4-len(recommended)]
            
#             recommended.extend(list(keyword_matches))
    
#     # Add products in similar price range if needed
#     if len(recommended) < 4:
#         min_price = float(product.price) * 0.8
#         max_price = float(product.price) * 1.2
        
#         price_matches = Product.objects.filter(
#             price__gte=min_price,
#             price__lte=max_price,
#             category=product.category 
#         ).exclude(
#             id=product_id
#         ).exclude(
#             id__in=[p.id for p in recommended]
#         ).order_by('?')[:4-len(recommended)]
        
#         recommended.extend(list(price_matches))
    
#     # Add random products from the same category if needed
#     if len(recommended) < 4:
#         random_products = Product.objects.filter(
#             category=product.category
#         ).exclude(
#             id=product_id
#         ).exclude(
#             id__in=[p.id for p in recommended]
#         ).order_by('?')[:4-len(recommended)]
        
#         recommended.extend(list(random_products))
    
#     product_data = {
#         'id': product.id,
#         'name': product.title,
#         'description': product.description,
#         'seller': product.seller,
#         'seller_email': product.seller.email,
#         'quantity': product.quantity,
#         'price': product.price,
#         'seller_rating': seller_avg_rating,
#         'image_url': product.image.url if product.image else 'https://via.placeholder.com/300x200?text=No+Image'
#     }

    
    
#     return render(request, 'shop/product_details.html', {
#         'product': product_data,
#         'reviews': product_reviews,
#         'seller_reviews': seller_reviews,
#         'seller_avg_rating': seller_avg_rating,
#         'seller_review_count': seller_reviews.count(),
#         'frequently_bought': frequently_bought,
#         'recommended': recommended
#     })



def product_details_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Get all reviews for this product
    product_reviews = Review.objects.filter(product=product).order_by('-created_at')
    
    # Get all reviews for this seller
    seller_reviews = Review.objects.filter(
        product__seller=product.seller
    ).select_related('product', 'user').order_by('-created_at')
    
    seller_avg_rating = seller_reviews.aggregate(
        avg=Avg('rating')
    )['avg'] or 0
    seller_avg_rating = round(seller_avg_rating, 1)
    
    # --- FREQUENTLY BOUGHT TOGETHER SECTION ---
    frequently_bought = []
    
    # Get all potential keywords from product keywords and title
    all_keywords = []
    if product.keywords:
        all_keywords.extend([k.strip().lower() for k in product.keywords.split(',') if k.strip()])
    title_words = product.title.lower().split()
    all_keywords.extend(title_words)
    
    # Find matching keyword pairs in both directions
    complementary_keywords = set()
    for keyword in all_keywords:
        # Find where keyword is main_keyword
        pairs = KeywordPair.objects.filter(
            main_keyword__iexact=keyword,
            category=product.category
        ).values_list('complementary_keyword', flat=True)
        complementary_keywords.update(pairs)
        
        # Find where keyword is complementary_keyword
        reverse_pairs = KeywordPair.objects.filter(
            complementary_keyword__iexact=keyword,
            category=product.category
        ).values_list('main_keyword', flat=True)
        complementary_keywords.update(reverse_pairs)
    
    # Find products matching complementary keywords
    if complementary_keywords:
        query = Q()
        for keyword in complementary_keywords:
            query |= (
                Q(title__icontains=keyword) | 
                Q(description__icontains=keyword) |
                Q(keywords__icontains=keyword)
            )
        
        matching_products = Product.objects.filter(
            query,
            category=product.category
        ).exclude(
            id=product.id
        ).order_by('?')[:4]  # Get 4 random matches
        
        frequently_bought = list(matching_products)
    
    # Fallback 1: Products bought by same customers
    if len(frequently_bought) < 4:
        users_who_bought = Order.objects.filter(
            product=product, 
            status='Complete'
        ).values_list('user', flat=True).distinct()
        
        if users_who_bought:
            user_purchased = Product.objects.filter(
                orders__user__in=users_who_bought,
                orders__status='Complete'
            ).exclude(
                id=product.id
            ).exclude(
                id__in=[p.id for p in frequently_bought]
            ).annotate(
                purchase_count=Count('orders')
            ).order_by('-purchase_count')[:4-len(frequently_bought)]
            
            frequently_bought.extend(list(user_purchased))
    
    # Fallback 2: Popular products in same category
    if len(frequently_bought) < 4:
        popular_products = Product.objects.filter(
            category=product.category
        ).exclude(
            id=product.id
        ).exclude(
            id__in=[p.id for p in frequently_bought]
        ).annotate(
            purchase_count=Count('orders', filter=Q(orders__status='Complete'))
        ).order_by('-purchase_count')[:4-len(frequently_bought)]
        
        frequently_bought.extend(list(popular_products))
    
    # Fallback 3: Random products from same category
    if len(frequently_bought) < 4:
        random_products = Product.objects.filter(
            category=product.category
        ).exclude(
            id=product.id
        ).exclude(
            id__in=[p.id for p in frequently_bought]
        ).order_by('?')[:4-len(frequently_bought)]
        
        frequently_bought.extend(list(random_products))
    
    # --- SIMILAR ITEMS SECTION ---
    recommended = []
    title_lower = product.title.lower()
    title_words = title_lower.split()
    
    # Find by color
    colors = ['red', 'blue', 'green', 'black', 'white', 'yellow', 'purple', 
              'orange', 'brown', 'gray', 'grey', 'pink', 'silver', 'gold']
    found_colors = [word for word in title_words if word in colors]
    
    if found_colors:
        color_filters = Q()
        for color in found_colors:
            color_filters |= Q(title__icontains=color)
        
        color_matches = Product.objects.filter(
            color_filters,
            category=product.category
        ).exclude(
            id=product.id
        ).order_by('?')[:2]
        
        recommended.extend(list(color_matches))
    
    # Find by product type
    product_type = title_words[-1] if title_words else ""
    if len(title_words) > 1 and len(title_words[-1]) <= 3:
        product_type = f"{title_words[-2]} {title_words[-1]}"
    
    specific_type = None
    if len(title_words) >= 2:
        specific_type = f"{title_words[-2]} {title_words[-1]}"
    
    if specific_type and len(recommended) < 4:
        type_matches = Product.objects.filter(
            title__icontains=specific_type,
            category=product.category
        ).exclude(
            id=product.id
        ).exclude(
            id__in=[p.id for p in recommended]
        ).order_by('?')[:2]
        
        recommended.extend(list(type_matches))
    
    if product_type and len(recommended) < 4:
        type_matches = Product.objects.filter(
            title__icontains=product_type,
            category=product.category
        ).exclude(
            id=product.id
        ).exclude(
            id__in=[p.id for p in recommended]
        ).order_by('?')[:2]
        
        recommended.extend(list(type_matches))
    
    # Find by keywords
    if product.keywords and len(recommended) < 4:
        keyword_list = [k.strip().lower() for k in product.keywords.split(',') if k.strip()]
        
        if keyword_list:
            keyword_filters = Q()
            for keyword in keyword_list:
                keyword_filters |= Q(keywords__icontains=keyword)
            
            keyword_matches = Product.objects.filter(
                keyword_filters,
                category=product.category
            ).exclude(
                id=product.id
            ).exclude(
                id__in=[p.id for p in recommended]
            ).order_by('?')[:4-len(recommended)]
            
            recommended.extend(list(keyword_matches))
    
    # Find by price range
    if len(recommended) < 4:
        min_price = float(product.price) * 0.8
        max_price = float(product.price) * 1.2
        
        price_matches = Product.objects.filter(
            price__gte=min_price,
            price__lte=max_price,
            category=product.category
        ).exclude(
            id=product.id
        ).exclude(
            id__in=[p.id for p in recommended]
        ).order_by('?')[:4-len(recommended)]
        
        recommended.extend(list(price_matches))
    
    # Final fallback
    if len(recommended) < 4:
        random_products = Product.objects.filter(
            category=product.category
        ).exclude(
            id=product.id
        ).exclude(
            id__in=[p.id for p in recommended]
        ).order_by('?')[:4-len(recommended)]
        
        recommended.extend(list(random_products))
    
    # Prepare context
    context = {
        'product': {
            'id': product.id,
            'name': product.title,
            'description': product.description,
            'seller': product.seller,
            'seller_email': product.seller.email,
            'quantity': product.quantity,
            'price': product.price,
            'seller_rating': seller_avg_rating,
            'image_url': product.image.url if product.image else 'https://via.placeholder.com/300x200?text=No+Image'
        },
        'reviews': product_reviews,
        'seller_reviews': seller_reviews,
        'seller_avg_rating': seller_avg_rating,
        'seller_review_count': seller_reviews.count(),
        'frequently_bought': frequently_bought,
        'recommended': recommended
    }
    
    return render(request, 'shop/product_details.html', context)



def update_cart(request, item_id):
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if request.user.is_authenticated:
            try:
                order = Order.objects.get(
                    user=request.user,
                    product_id=item_id,
                    status='Pending'
                )
                
                # Get current quantity
                current_quantity = order.quantity
                
                # Determine new quantity based on action
                if action == 'add':
                    new_quantity = current_quantity + 1
                elif action == 'subtract':
                    new_quantity = current_quantity - 1
                else:
                    # If direct quantity provided (fallback to original behavior)
                    new_quantity = int(request.POST.get('quantity', 0))
                
                if new_quantity > 0:
                    order.quantity = new_quantity
                    order.save()
                else:
                    order.delete()
            except Order.DoesNotExist:
                pass
        else:
            cart = request.session.get('cart_items', [])
            
            if isinstance(cart, list):
                for item in cart:
                    if item.get('id') == item_id:
                        current_quantity = item['quantity']
                        
                        if action == 'add':
                            item['quantity'] = current_quantity + 1
                        elif action == 'subtract':
                            item['quantity'] = current_quantity - 1
                            if item['quantity'] <= 0:
                                cart.remove(item)
                        break
                
                request.session['cart_items'] = cart
                request.session.modified = True
    
    return redirect('cart')


def remove_from_cart(request, item_id):
    if request.user.is_authenticated:
        try:
            order = Order.objects.get(
                user=request.user,
                product_id=item_id,
                status='Pending'
            )
            order.delete()
            messages.success(request, "Item removed from cart successfully.")
        except Order.DoesNotExist:
            messages.error(request, "Item not found in your cart.")
    else:
        cart_items = request.session.get('cart_items', [])
        
        if isinstance(cart_items, list):
            cart_items = [item for item in cart_items if item.get('id') != item_id]
            request.session['cart_items'] = cart_items
        
        else:
            cart = request.session.get('cart', {})
            if str(item_id) in cart:
                del cart[str(item_id)]
                request.session['cart'] = cart
        
        request.session.modified = True
        messages.success(request, "Item removed from cart successfully.")
    
    return redirect('cart')


def add_to_cart(request, product_id):
    """
    Add a product to the user's cart with stock management.
    Handles both authenticated and non-authenticated users.
    """
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity', 1))
            product = Product.objects.get(id=product_id)

            # Check if requested quantity is valid
            if quantity <= 0:
                messages.error(request, "Please select a valid quantity.")
                return redirect(request.META.get('HTTP_REFERER', 'home'))

            if product.quantity <= 0:
                messages.error(request, "This product is out of stock.")
                return redirect(request.META.get('HTTP_REFERER', 'home'))

            if quantity > product.quantity:
                messages.error(request, f"Sorry, only {product.quantity} items are available.")
                return redirect(request.META.get('HTTP_REFERER', 'home'))

            if request.user.is_authenticated:
                existing_order = Order.objects.filter(
                    user=request.user,
                    product=product,
                    status='Pending'
                ).first()

                if existing_order and (existing_order.quantity + quantity) > product.quantity:
                    messages.error(request, f"Cannot add more items. Only {product.quantity} in stock.")
                    return redirect(request.META.get('HTTP_REFERER', 'home'))

                if existing_order:
                    existing_order.quantity += quantity
                    existing_order.total_price = existing_order.quantity * product.price
                    existing_order.save()
                    messages.success(request, f"Updated cart: {product.title} (Quantity: {existing_order.quantity})")
                else:
                    Order.objects.create(
                        user=request.user,
                        product=product,
                        quantity=quantity,
                        total_price=quantity * product.price,
                        status='Pending'
                    )
                    messages.success(request, f"Added {quantity} of {product.title} to your cart.")
            else:
                cart_items = request.session.get('cart_items', [])
                product_exists = False

                for item in cart_items:
                    if item['product_id'] == product_id:
                        if (item['quantity'] + quantity) > product.quantity:
                            messages.error(request, f"Cannot add more items. Only {product.quantity} in stock.")
                            return redirect(request.META.get('HTTP_REFERER', 'home'))

                        item['quantity'] += quantity
                        item['total_price'] = item['quantity'] * float(product.price)
                        product_exists = True
                        messages.success(request, f"Updated cart: {product.title} (Quantity: {item['quantity']})")
                        break

                if not product_exists:
                    cart_items.append({
                        'product_id': product_id,
                        'title': product.title,
                        'price': float(product.price),
                        'image_url': product.image.url if product.image else '',
                        'quantity': quantity,
                        'total_price': quantity * float(product.price)
                    })
                    messages.success(request, f"Added {quantity} of {product.title} to your cart.")

                request.session['cart_items'] = cart_items
                request.session.modified = True

        except Product.DoesNotExist:
            messages.error(request, "Product not found.")
        except ValueError:
            messages.error(request, "Invalid quantity specified.")
        except Exception as e:
            messages.error(request, f"Error adding to cart: {str(e)}")

        return redirect(request.META.get('HTTP_REFERER', 'home'))

    return redirect('home')

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if request.method == 'POST':
        delivery_address = request.POST.get('delivery_address')
        user = request.user

        # Save each cart item as an order
        order_ids = []  # to store created order IDs
        for product_id, item in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                quantity = int(item['quantity'])
                if quantity > product.quantity:
                    messages.error(request, f"Not enough stock for {product.title}")
                    return redirect('checkout')

                # Reduce product stock
                product.quantity -= quantity
                product.save()

                # Create order
                order = Order.objects.create(
                    user=user,
                    product=product,
                    quantity=quantity,
                    delivery_address=delivery_address,
                )
                order_ids.append(order.id)

            except Product.DoesNotExist:
                continue

        # Clear cart
        request.session['cart'] = {}

        # Redirect to confirmation of the first order
        if order_ids:
            return redirect('order_confirmation', order_id=order_ids[0])
        else:
            messages.error(request, "No valid orders could be processed.")
            return redirect('checkout')

    # GET method (just render checkout page)
    return render(request, 'shop/checkout.html')


def user_dashboard(request):
    """
    Dashboard for normal users to view their orders and rate sellers.
    """
    if not request.user.is_authenticated:
        messages.warning(request, "Please log in to view your dashboard.")
        return redirect('login')
    
    orders = Order.objects.filter(
        user=request.user
    ).exclude(
        status='Pending'
    ).select_related(
        'product', 'product__seller'
    ).annotate(
        is_older_than_7_days=ExpressionWrapper(
            Q(created_at__lt=timezone.now() - timedelta(days=7)),
            output_field=BooleanField()
        )
    ).annotate(
        is_older_than_1_minute=ExpressionWrapper(
            Q(created_at__lt=timezone.now() - timedelta(minutes=1)),
            output_field=BooleanField()
        )
    ).order_by('-created_at')
        
    return render(request, 'shop/user_dashboard.html', {'orders': orders})

def seller_dashboard(request):
    """
    Dashboard for sellers to view statistics and manage their products.
    """
    if not request.user.is_authenticated:
        messages.warning(request, "Please log in to access your seller dashboard.")
        return redirect('login')
    
    products = Product.objects.filter(seller=request.user)
    
    total_products = products.count()

    seller_orders = Order.objects.filter(
        product__seller=request.user
    ).select_related(
        'user', 'product'
    ).order_by('-created_at')
    
    completed_orders = Order.objects.filter(
        product__seller=request.user,
        status='Complete'
    )
    
    total_sales = completed_orders.aggregate(
        total=models.Sum('total_price')
    )['total'] or 0
    
    seller_reviews = Review.objects.filter(
        product__seller=request.user
    ).select_related(
        'product', 'user'
    ).order_by('-created_at')
    
    avg_rating = seller_reviews.aggregate(
        avg=models.Avg('rating')
    )['avg'] or 0
    
    avg_rating = round(avg_rating, 1)
    
    stats = {
        'total_sales': total_sales,
        'total_products': total_products,
        'rating': avg_rating,
    }
    
    context = {
        'stats': stats,
        'products': products,
        'seller_orders': seller_orders,
        'seller_reviews': seller_reviews
    }
    return render(request, 'shop/seller_dashboard.html', context)

def admin_dashboard(request):
    """
    Dashboard for admin to view analytics and manage platform.
    """
    if not request.user.is_authenticated or not request.user.is_staff:
        messages.error(request, "You don't have permission to access the admin dashboard.")
        return redirect('home')
    
    # Basic stats - Modified to count anyone who has listed a product as a seller
    all_users = User.objects.filter(is_staff=False)
    total_sellers = User.objects.filter(products__isnull=False).distinct().count()
    total_orders = Order.objects.filter(status='Complete')
    total_sales = total_orders.aggregate(total=Sum('total_price'))['total'] or 0
    total_products = Product.objects.count()

    # Monthly order trends (last 12 months) - Include quantities for accurate unit counts
    monthly_orders = Order.objects.filter(
        status='Complete'
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        order_count=Count('id'),
        revenue=Sum('total_price'),
        units_sold=Sum('quantity')  # Added units sold
    ).order_by('-month')[:12]

    # Category performance - Include units sold
    category_stats = Product.objects.values('category').annotate(
        product_count=Count('id'),
        total_orders=Count('orders', filter=Q(orders__status='Complete')),
        total_revenue=Sum('orders__total_price', filter=Q(orders__status='Complete')),
        units_sold=Sum('orders__quantity', filter=Q(orders__status='Complete'))  # Added units sold
    ).order_by('-total_revenue')

    # User growth by month
    user_growth = User.objects.filter(
        is_staff=False
    ).annotate(
        month=TruncMonth('date_joined')
    ).values('month').annotate(
        new_users=Count('id')
    ).order_by('-month')[:12]

    top_products = Product.objects.annotate(
    total_sold=Sum('orders__quantity', filter=Q(orders__status='Complete')),
    revenue=Sum('orders__total_price', filter=Q(orders__status='Complete'))
    ).exclude(total_sold=None).order_by('-total_sold')[:10].values(
        'id', 'title', 'category', 'total_sold', 'revenue'
    )

    # Order status distribution - Explanation of what each status means
    order_status_dist = Order.objects.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    # Add status descriptions
    status_descriptions = {
        'Pending': 'In cart, not checked out',
        'Processing': 'Paid, being prepared',
        'Complete': 'Delivered to customer',
        'Cancelled': 'Order was cancelled'
    }
    
    for status_item in order_status_dist:
        status_item['description'] = status_descriptions.get(status_item['status'], '')

    # Seller performance - Include units sold
    top_sellers = User.objects.filter(
        products__isnull=False
    ).annotate(
        total_sales=Sum('products__orders__total_price', filter=Q(products__orders__status='Complete')),
        total_orders=Count('products__orders', filter=Q(products__orders__status='Complete')),
        products_count=Count('products', distinct=True),
        units_sold=Sum('products__orders__quantity', filter=Q(products__orders__status='Complete'))
    ).exclude(total_sales=None).order_by('-total_sales')[:10].values(
        'id', 'username', 'first_name', 'last_name', 'total_sales', 'total_orders', 'products_count', 'units_sold'
    )

    stats = {
        'user_count': all_users.count(),
        'seller_count': total_sellers,
        'total_sales': total_sales,
        'total_products': total_products,
        # JSON serialized data for charts
        'monthly_orders': json.dumps(list(monthly_orders), cls=DjangoJSONEncoder),
        'category_stats': json.dumps(list(category_stats), cls=DjangoJSONEncoder),
        'user_growth': json.dumps(list(user_growth), cls=DjangoJSONEncoder),
        'order_status_dist': json.dumps(list(order_status_dist), cls=DjangoJSONEncoder),
        # Raw data for tables
        'top_products_data': list(top_products),
        'top_sellers_data': list(top_sellers),
        # Keep the serialized versions for any JavaScript that might need them
        'top_products': json.dumps(list(top_products), cls=DjangoJSONEncoder),
        'top_sellers': json.dumps(list(top_sellers), cls=DjangoJSONEncoder)
    }
    
    formatted_users = []
    for user in all_users:
        # Anyone who has listed a product is a seller
        has_products = Product.objects.filter(seller=user).exists()
        user_orders = Order.objects.filter(user=user)
        total_spent = user_orders.filter(status='Complete').aggregate(
            total=Sum('total_price'))['total'] or 0
            
        formatted_users.append({
            'id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': 'Seller' if has_products else 'Buyer',
            'email': user.email,
            'date_joined': user.date_joined,
            'total_orders': user_orders.count(),
            'total_spent': total_spent
        })
    
    from datetime import datetime, timedelta
    from dateutil.relativedelta import relativedelta
    # In your admin_dashboard view:
    current_date = datetime.now()
    three_months_ago = current_date - relativedelta(months=2)  # Gets exactly 3 months (current + 2 previous)

    monthly_orders = Order.objects.filter(
        status='Complete',
        created_at__gte=three_months_ago
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        order_count=Count('id'),
        revenue=Sum('total_price'),
        units_sold=Sum('quantity')
    ).order_by('month')  # Order chronologically

    print("monthly_orders")
    print(monthly_orders)

    context = {
        'stats': stats,
        'users': formatted_users,
        'monthly_orders':monthly_orders
    }
    return render(request, 'shop/admin_dashboard.html', context)

def product_upload(request):
    """
    Page for sellers to upload new products.
    """
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to upload products.")
        return redirect('login')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        quantity = request.POST.get('quantity')
        category = request.POST.get('category')
        price = request.POST.get('price', '0')
        condition = request.POST.get('condition')  # ✅ get condition
        
        keywords_list = request.POST.getlist('keywords')
        keywords = ', '.join([k for k in keywords_list if k.strip()])
        
        if not all([title, description, quantity, category, condition]):
            messages.error(request, "Please fill out all required fields.")
            return render(request, 'shop/product_upload.html')
        
        try:
            product = Product(
                title=title,
                description=description,
                quantity=int(quantity),
                category=category,
                price=float(price) if price else 0.0,
                condition=condition,  # ✅ save condition
                keywords=keywords,
                seller=request.user
            )
            
            if 'image' in request.FILES:
                product.image = request.FILES['image']
            
            product.save()
            
            print(f"Product saved with ID: {product.id}")
            
            messages.success(request, "Product successfully uploaded!")
            
            return redirect('seller_dashboard')
        except Exception as e:
            print(f"Error saving product: {str(e)}")
            messages.error(request, f"Error saving product: {str(e)}")
    
    return render(request, 'shop/product_upload.html')


def delete_user(request, user_id):
    """
    Admin can delete users or sellers.
    """
    
    user = get_object_or_404(User, id=user_id)
    if user.is_staff:
        return redirect('admin_dashboard')
    
    user.delete()
    return redirect('admin_dashboard')


def sales_data_api(request):
    monthly_data = (
        Order.objects
        .filter(status='Completed')
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total_revenue=Sum('total_price'), total_orders=Count('id'))
        .order_by('month')
    )
    monthly = list(monthly_data)
    return JsonResponse({'monthly': monthly})


@login_required
def edit_user(request, user_id):
    """
    Admin can edit user email.
    """
    if not request.user.is_staff:
        messages.error(request, "You don't have permission to edit users.")
        return redirect('home')
    
    user_to_edit = get_object_or_404(User, id=user_id)
    
    if user_to_edit.is_staff and request.user != user_to_edit:
        messages.error(request, "You don't have permission to edit other admin users.")
        return redirect('admin_dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        if email:
            # Validate university email domain (same validation as signup)
            if not email.endswith('@siswa.unimas.my'):
                messages.error(request, "Please use a university email address (@siswa.unimas.my).")
                return redirect('admin_dashboard')
            
            # Validate student ID format (should be numbers before the @ symbol)
            username_part = email.split('@')[0]
            if not username_part.isdigit():
                messages.error(request, "University email should contain your student ID (numbers only) before the @ symbol.")
                return redirect('admin_dashboard')
              # Check if another user already has the same email (excluding the current user)
            if User.objects.exclude(id=user_id).filter(email=email).exists():
                messages.error(request, "Email address is already in use by another user.")
                return redirect('admin_dashboard')
                
            try:
                # Save the email change
                old_email = user_to_edit.email
                user_to_edit.email = email
                user_to_edit.username = email  # Also update username to match email
                user_to_edit.save()
                
                messages.success(request, f"User {user_to_edit.username}'s email has been updated from {old_email} to {email}.")
                
                # Log the change for debugging
                logger = logging.getLogger(__name__)
                logger.info(f"Admin {request.user.username} changed user {user_id} email from {old_email} to {email}")
                
            except Exception as e:
                messages.error(request, f"Error updating email: {str(e)}")
                logger = logging.getLogger(__name__)
                logger.error(f"Error updating user {user_id} email: {str(e)}")
        else:
            messages.error(request, "Email is required.")
            
    return redirect('admin_dashboard')

class CustomPasswordResetView(PasswordResetView):
    template_name = 'shop/password_reset_form.html'
    email_template_name = 'shop/password_reset_email.html'
    html_email_template_name = 'shop/password_reset_email.html'
    subject_template_name = 'shop/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')

@login_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.seller != request.user:
        messages.error(request, "You don't have permission to edit this product.")
        return redirect('seller_dashboard')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        category = request.POST.get('category')
        keywords = request.POST.get('keywords')
        
        product.title = title
        product.description = description
        product.price = price
        product.quantity = quantity
        product.category = category
        product.keywords = keywords
        
        if 'image' in request.FILES:
            product.image = request.FILES['image']
        
        product.save()
        messages.success(request, f"Product '{title}' has been updated successfully!")
        return redirect('seller_dashboard')
    
    return render(request, 'shop/edit_product.html', {'product': product})

@login_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.seller != request.user:
        messages.error(request, "You don't have permission to delete this product.")
        return redirect('seller_dashboard')
    
    if request.method == 'POST':
        if product.orders.exists():
            messages.warning(request, 
                "This product has existing orders and cannot be fully deleted. "
                "It has been marked as out of stock instead.")
            product.quantity = 0
            product.save()
        else:
            product_title = product.title
            product.delete()
            messages.success(request, f"Product '{product_title}' has been deleted successfully!")
        
        return redirect('seller_dashboard')
    
    return render(request, 'shop/delete_product.html', {'product': product})

from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction

@login_required
def update_order_status(request, order_id):
    """
    Update the status of an order (for sellers)
    """
    order = get_object_or_404(Order, id=order_id, product__seller=request.user)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        old_status = order.status

        if new_status in [status[0] for status in Order.STATUS_CHOICES]:
            if new_status == 'Cancelled' and old_status == 'Processing':
                # If cancelling a Processing order, restore stock
                with transaction.atomic():
                    product = order.product
                    product.quantity += order.quantity
                    product.save()
                    
                    order.status = new_status
                    order.save()
                    messages.success(request, f"Order #{order.id} cancelled and stock restored.")
            else:
                order.status = new_status
                if new_status == 'Complete':
                    order.delivered_at = timezone.now()  # ✅ Mark delivery timestamp
                order.save()
                messages.success(request, f"Order #{order.id} status updated to {new_status}")
        else:
            messages.error(request, "Invalid status")
    
    return redirect('seller_dashboard')



def send_order_confirmation_email(user, orders, total_amount, delivery_address):
    """
    Send order confirmation email to the user using Django templates
    """
    try:
        subject = 'Order Confirmation - EcoShop'
        
        # Create context for email template
        context = {
            'user': user,
            'orders': orders,
            'total_amount': total_amount,
            'delivery_address': delivery_address,
            'order_date': orders[0].created_at if orders else None,
            'site_name': 'EcoShop',
            'current_year': datetime.datetime.now().year
        }
        
        # Render HTML email template
        try:
            html_message = render_to_string('shop/order_confirmation_email.html', context)
        except Exception as e:
            logging.getLogger(__name__).warning(f"Could not render HTML template: {str(e)}")
            html_message = None
        
        # Render plain text email template
        try:
            plain_message = render_to_string('shop/order_confirmation_email.txt', context)
        except Exception as e:
            logging.getLogger(__name__).warning(f"Could not render text template: {str(e)}")
            # Fallback to simple plain text message
            plain_message = f"""
Order Confirmation - EcoShop

Hello {user.first_name or user.username}!

Your order has been successfully placed and is being processed.

Order Details:
"""
            for order in orders:
                plain_message += f"- {order.product.title} (Qty: {order.quantity}) - RM {order.total_price:.2f}\n"
            
            plain_message += f"""
Total: RM {total_amount:.2f}
Delivery Address: {delivery_address}
Payment Method: Cash on Delivery

Thank you for choosing EcoShop!

Best regards,
The EcoShop Team
"""
        
        # Send email
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        logging.getLogger(__name__).info(f"Order confirmation email sent successfully to {user.email}")
        return True
        
    except Exception as e:
        logging.getLogger(__name__).error(f"Failed to send order confirmation email to {user.email}: {str(e)}")
        return False

def search_view(request):
    query = request.GET.get('q', '').strip()
    
    if not query:
        return render(request, 'shop/search_results.html', {
            'query': query,
            'results': [],
            'count': 0
        })
    
    # Your existing search logic remains unchanged
    terms = [term.lower() for term in query.split() if len(term) > 2] 
    original_query_lower = query.lower()
    
    title_exact_matches = []
    
    if terms:
        query_for_title = terms[0]
        matches = Product.objects.filter(
            title__iregex=r'\b{}\b'.format(query_for_title)
        )
        
        if matches.exists():
            title_exact_matches = list(matches)
        else:
            matches = Product.objects.filter(
                title__icontains=query_for_title
            )
            if matches.exists():
                title_exact_matches = list(matches)
    
    results = []
    
    if title_exact_matches:
        title_exact_matches = list(set(title_exact_matches)) 
        
        scored_results = []
        for product in title_exact_matches:
            score = 0
            title_lower = product.title.lower()
            
            if original_query_lower == title_lower:
                score += 100 
            
            matched_terms = 0
            for term in terms:
                if term in title_lower:
                    matched_terms += 1
                    score += 10
            
            if matched_terms == len(terms):
                score += 30
                
            score -= len(title_lower) * 0.1
            
            if title_lower.startswith(original_query_lower):
                score += 15
                
            if original_query_lower in title_lower:
                score += 20
                
            product.relevance_score = score
            scored_results.append(product)
            
        results = sorted(scored_results, key=lambda p: p.relevance_score, reverse=True)
    else:
        broader_matches = Product.objects.filter(
            Q(title__icontains=original_query_lower) |
            Q(description__icontains=original_query_lower) |
            Q(category__icontains=original_query_lower) |
            Q(keywords__icontains=original_query_lower)
        ).distinct()
        
        if broader_matches.exists():
            results = broader_matches
    
    # Add seller ratings after search algorithm completes
    seller_ids = [product.seller_id for product in results]
    
    # Get all ratings in a single query for better performance
    if seller_ids:
        seller_ratings = {}
        seller_review_counts = {}
        
        for seller_id in set(seller_ids):
            seller_reviews = Review.objects.filter(product__seller_id=seller_id)
            avg_rating = seller_reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0
            seller_ratings[seller_id] = round(avg_rating, 1)
            seller_review_counts[seller_id] = seller_reviews.count()
        
        # Attach ratings to each product
        for product in results:
            product.seller_rating = seller_ratings.get(product.seller_id, 0)
            product.seller_review_count = seller_review_counts.get(product.seller_id, 0)
    
    context = {
        'query': query,
        'results': results,
        'count': len(results),
        'no_matches': len(results) == 0 and query != ''
    }
    
    return render(request, 'shop/search_results.html', context)

@login_required
def respond_to_review(request, review_id):
    """
    Allows sellers to respond to a review on their product
    """
    review = get_object_or_404(Review, id=review_id, product__seller=request.user)
    
    if request.method == 'POST':
        response_text = request.POST.get('response', '').strip()
        
        if response_text:
            review.seller_response = response_text
            review.save()
            messages.success(request, "Your response has been saved.")
        else:
            messages.error(request, "Response cannot be empty.")
    
    return redirect('seller_dashboard')

@login_required
def submit_review(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        
        try:
            order = Order.objects.get(id=order_id, user=request.user)
            
            existing_review = Review.objects.filter(product=order.product, user=request.user).first()
            
            if existing_review:
                existing_review.rating = rating
                existing_review.comment = comment
                existing_review.save()
                messages.success(request, "Your review has been updated!")
            else:
                Review.objects.create(
                    product=order.product,
                    user=request.user,
                    rating=rating,
                    comment=comment
                )
                messages.success(request, "Your review has been submitted!")
                
        except Order.DoesNotExist:
            messages.error(request, "Order not found or not authorized.")
        except Exception as e:
            messages.error(request, f"Error submitting review: {str(e)}")
            
    return redirect('user_dashboard')

@login_required
def delete_review(request, review_id):
    """
    Allows users to delete their own reviews
    """
    review = get_object_or_404(Review, id=review_id, user=request.user)
    
    if request.method == 'POST':
        review.delete()
        messages.success(request, "Your review has been deleted successfully!")
    else:
        messages.error(request, "Invalid request method.")
        
    return redirect('user_dashboard')

def simple_password_reset(request):
    """
    Simple password reset without email verification with same validation as signup
    """
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        if not email:
            messages.error(request, "Email is required.")
            return render(request, 'shop/simple_password_reset.html')
            
        if not new_password:
            messages.error(request, "New password is required.")
            return render(request, 'shop/simple_password_reset.html')
            
        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'shop/simple_password_reset.html')
        
        # Use the same password validation as signup form
        import re
        pattern = re.compile(
            r'^(?=.*[a-z])'        # at least one lowercase letter
            r'(?=.*[A-Z])'         # at least one uppercase letter
            r'(?=.*\d)'            # at least one digit
            r'(?=.*[@#$!%*?&])'    # at least one special character
            r'.{8,}$'              # at least 8 characters
        )
        if not pattern.match(new_password):
            messages.error(request, "Password must be at least 8 characters long and include uppercase, lowercase, a number, and a special character (@, #, $, !, %, *, ?, &).")
            return render(request, 'shop/simple_password_reset.html')
        
        try:
            # Find user by email
            user = User.objects.get(email=email)
            
            # Set new password
            user.set_password(new_password)
            user.save()
            
            messages.success(request, "Your password has been reset successfully! You can now log in with your new password.")
            return redirect('login')
            
        except User.DoesNotExist:
            messages.error(request, "No user found with this email address.")
            
        except Exception as e:
            messages.error(request, f"Error resetting password: {str(e)}")
    
    return render(request, 'shop/simple_password_reset.html')



@login_required
def leave_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    # Check if user has already reviewed
    existing_review = Review.objects.filter(product=product, user=request.user).first()
    if existing_review:
        messages.warning(request, "You have already reviewed this product.")
        return redirect('order')

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, "Thank you for your review!")
            return redirect('order')
    else:
        form = ReviewForm()

    return render(request, 'shop/leave_review.html', {'form': form, 'product': product})


def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    order_items = [order]  # If you have multiple orders, adjust this accordingly
    total_amount = order.total_price
    payment_method = order.status  # Or another field if payment_method is separate
    address = order.delivery_address
    order_date = order.created_at

    return render(request, 'shop/order_confirmation.html', {
        'order_items': order_items,
        'total_amount': total_amount,
        'payment_method': payment_method,
        'address': address,
        'order_date': order_date,
        'order': order,
    })




def upload_knowledge_base(request):
    if request.method == 'POST':
        form = KnowledgeBaseUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data['file']

            try:
                decoded_file = file.read().decode('utf-8').splitlines()
                reader = csv.DictReader(decoded_file)
                for row in reader:
                    KnowledgeBaseEntry.objects.create(
                        question=row.get('question'),
                        answer=row.get('answer'),
                        category=row.get('category', '')
                    )
                messages.success(request, "Knowledge base uploaded successfully.")
                return redirect('upload_kb')
            except Exception as e:
                messages.error(request, f"Upload failed: {str(e)}")
    else:
        form = KnowledgeBaseUploadForm()

    return render(request, 'upload_kb.html', {'form': form})





def keyword_list(request):
    keywords = KeywordPair.objects.all().order_by('main_keyword')
    return render(request, 'shop/keyword_list.html', {'keywords': keywords})

def keyword_create(request):
    if request.method == 'POST':
        main_keyword = request.POST.get('main_keyword')
        complementary_keyword = request.POST.get('complementary_keyword')
        category = request.POST.get('category')
        
        KeywordPair.objects.create(
            main_keyword=main_keyword,
            complementary_keyword=complementary_keyword,
            category=category
        )
        messages.success(request, 'Keyword pair created successfully!')
        return redirect('keyword_list')
    
    return render(request, 'shop/keyword_form.html', {'action': 'Create'})

def keyword_update(request, pk):
    keyword = get_object_or_404(KeywordPair, pk=pk)
    
    if request.method == 'POST':
        keyword.main_keyword = request.POST.get('main_keyword')
        keyword.complementary_keyword = request.POST.get('complementary_keyword')
        keyword.category = request.POST.get('category')
        keyword.save()
        messages.success(request, 'Keyword pair updated successfully!')
        return redirect('keyword_list')
    
    return render(request, 'shop/keyword_form.html', {'action': 'Update', 'keyword': keyword})

def keyword_delete(request, pk):
    keyword = get_object_or_404(KeywordPair, pk=pk)
    
    if request.method == 'POST':
        keyword.delete()
        messages.success(request, 'Keyword pair deleted successfully!')
        return redirect('keyword_list')
    
    return render(request, 'shop/keyword_confirm_delete.html', {'keyword': keyword})

def import_data(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()
        
        try:
            if file_extension == '.csv':
                df = pd.read_csv(uploaded_file)
            elif file_extension in ['.xlsx', '.xls']:
                df = pd.read_excel(uploaded_file)
            else:
                messages.error(request, 'Unsupported file format. Please upload CSV or Excel file.')
                return redirect('import_data')
            
            # Check if required columns exist
            required_columns = ['main_keyword', 'complementary_keyword', 'category']
            if not all(col in df.columns for col in required_columns):
                messages.error(request, 'File must contain columns: main_keyword, complementary_keyword, category')
                return redirect('import_data')
            
            # Create records
            records = []
            for _, row in df.iterrows():
                records.append(KeywordPair(
                    main_keyword=row['main_keyword'],
                    complementary_keyword=row['complementary_keyword'],
                    category=row['category']
                ))
            
            KeywordPair.objects.bulk_create(records)
            messages.success(request, f'Successfully imported {len(records)} keyword pairs!')
            return redirect('keyword_list')
        
        except Exception as e:
            messages.error(request, f'Error importing file: {str(e)}')
            return redirect('import_data')
    
    return render(request, 'shop/import_data.html')