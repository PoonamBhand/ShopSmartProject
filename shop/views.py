from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product, CartItem, Order, OrderItem, Category


# Home view
def home(request):
    categories = Category.objects.all()
    products = Product.objects.all()
    return render(request, 'shop/home.html', {'categories': categories, 'products': products})


# Product list view
def product_list(request, category_slug=None):
    categories = Category.objects.all()
    products = Product.objects.all()
    if category_slug:
        products = products.filter(category__slug=category_slug)
    return render(request, 'shop/product_list.html', {'categories': categories, 'products': products})


# Add to cart view with size/color/quantity
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        size = request.POST.get('size', product.size)
        color = request.POST.get('color', product.color)
        quantity = int(request.POST.get('quantity', 1))

        # Check if item with same product + size + color already exists in cart
        cart_item, created = CartItem.objects.get_or_create(
            user=request.user,
            product=product,
            size=size,
            color=color
        )
        if not created:
            cart_item.quantity += quantity
        else:
            cart_item.quantity = quantity
        cart_item.save()

    return redirect('cart')


# Cart view
@login_required
def cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.subtotal() for item in cart_items)
    return render(request, 'shop/cart.html', {'cart_items': cart_items, 'total': total})


# Remove from cart
@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    cart_item.delete()
    return redirect('cart')


# Checkout view
@login_required
# Checkout view
@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.subtotal() for item in cart_items)

    if request.method == "POST":
        order = Order.objects.create(user=request.user, total_price=total)
        for item in cart_items:
            # Safely limit the length of size and color to match DB constraints
            safe_size = item.size[:50]  # adjust max length according to your model
            safe_color = item.color[:50]  # if needed

            OrderItem.objects.create(
                order=order,
                product=item.product,
                size=safe_size,
                color=safe_color,
                quantity=item.quantity,
                price=item.product.price
            )

        # Clear cart after order
        cart_items.delete()
        return redirect('order_success')

    return render(request, 'shop/checkout.html', {'cart_items': cart_items, 'total': total})



# Order success page
@login_required
def order_success(request):
    return render(request, 'shop/order_success.html')


# Order history
@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/order_history.html', {'orders': orders})

# Product detail view
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'shop/product_detail.html', {'product': product})


