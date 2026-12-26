from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, RegisterForm
from .models import Category, Order, OrderItem, Product


def product_list(request):
    products = Product.objects.select_related("category")
    categories = Category.objects.all()
    q = request.GET.get("q", "").strip()
    cat = request.GET.get("category", "")
    sort = request.GET.get("sort", "new")

    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if cat:
        products = products.filter(category__slug=cat)
    products = products.order_by({"low": "price", "high": "-price", "name": "name"}.get(sort, "-created"))

    return render(request, "store/product_list.html", {
        "products": products,
        "categories": categories,
        "q": q,
        "active_category": cat,
        "sort": sort,
        "show_hero": not (q or cat),
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related = Product.objects.filter(category=product.category).exclude(pk=product.pk)[:4]
    return render(request, "store/product_detail.html", {"product": product, "related": related})


def cart_detail(request):
    cart = Cart(request)
    return render(request, "store/cart.html", {"items": list(cart), "total": cart.total})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = Cart(request)
    try:
        qty = max(1, int(request.POST.get("quantity", 1)))
    except ValueError:
        qty = 1
    before = cart.data.get(str(product.id), 0)
    after = cart.add(product, qty)
    if product.stock == 0:
        message, ok = f"{product.name} is out of stock.", False
    elif after == before:
        message, ok = f"Only {product.stock} of {product.name} available.", False
    else:
        message, ok = f"Added {product.name} to your cart.", True

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": ok, "message": message, "count": len(cart)})
    (messages.success if ok else messages.warning)(request, message)
    return redirect(request.POST.get("next") or "cart")


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    try:
        qty = int(request.POST.get("quantity", 1))
    except ValueError:
        qty = 1
    Cart(request).add(product, qty, override=True)
    return redirect("cart")


@require_POST
def cart_remove(request, product_id):
    Cart(request).remove(product_id)
    messages.info(request, "Item removed from your cart.")
    return redirect("cart")


@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, "Your cart is empty. Pick something fun first.")
        return redirect("home")

    initial = {"full_name": request.user.get_full_name(), "email": request.user.email}
    form = CheckoutForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.save()
                total = 0
                for item in list(cart):
                    # lock the row so two buyers can't take the last unit
                    product = Product.objects.select_for_update().get(pk=item["product"].pk)
                    if item["quantity"] > product.stock:
                        raise ValueError(f"Not enough stock for {product.name}.")
                    product.stock -= item["quantity"]
                    product.save(update_fields=["stock"])
                    OrderItem.objects.create(
                        order=order, product=product, name=product.name,
                        price=product.price, quantity=item["quantity"],
                    )
                    total += product.price * item["quantity"]
                order.total = total
                order.status = "paid"  # demo: no real payment gateway
                order.save()
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("cart")
        cart.clear()
        return redirect("order_success", order_id=order.pk)

    return render(request, "store/checkout.html", {"form": form, "items": list(cart), "total": cart.total})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "store/order_success.html", {"order": order})


@login_required
def order_list(request):
    orders = request.user.orders.prefetch_related("items")
    return render(request, "store/orders.html", {"orders": orders})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to Pop Market, {user.username}!")
        return redirect("home")
    return render(request, "registration/register.html", {"form": form})
