from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CheckoutForm, ShoeForm
from .models import Category, Order, OrderItem, Shoe


def build_cart_context(session):
    cart = session.get('cart', {})
    items = []
    total_price = 0
    total_count = 0

    for key, qty in cart.items():
        if ':' not in key:
            continue
        shoe_id, size = key.split(':', 1)
        try:
            shoe = Shoe.objects.get(pk=int(shoe_id))
            qty = int(qty)
        except (Shoe.DoesNotExist, ValueError, TypeError):
            continue
        if qty <= 0:
            continue

        subtotal = shoe.price * qty
        total_price += subtotal
        total_count += qty
        items.append({
            'key': key,
            'shoe': shoe,
            'size': size,
            'quantity': qty,
            'subtotal': subtotal,
        })

    return items, total_price, total_count


def get_shoe_cart_qty(cart, shoe_id, ignore_key=None):
    total = 0
    for key, qty in cart.items():
        if key == ignore_key:
            continue
        if key.startswith(f'{shoe_id}:'):
            try:
                total += int(qty)
            except (ValueError, TypeError):
                pass
    return total


def shoe_list(request):
    categories = Category.objects.all()
    shoes = Shoe.objects.select_related('category').all()

    selected_category = request.GET.get('category', '').strip()
    query = request.GET.get('q', '').strip()

    if selected_category.isdigit():
        shoes = shoes.filter(category_id=int(selected_category))
    if query:
        shoes = shoes.filter(Q(name__icontains=query) | Q(brand__icontains=query))

    _, _, cart_count = build_cart_context(request.session)
    return render(request, 'store/shoe_list.html', {
        'shoes': shoes,
        'categories': categories,
        'selected_category': selected_category,
        'query': query,
        'cart_count': cart_count,
    })


def shoe_detail(request, pk):
    shoe = get_object_or_404(Shoe.objects.select_related('category'), pk=pk)
    _, _, cart_count = build_cart_context(request.session)
    return render(request, 'store/shoe_detail.html', {
        'shoe': shoe,
        'sizes': shoe.get_sizes_list(),
        'cart_count': cart_count,
    })


@require_POST
def add_to_cart(request, pk):
    shoe = get_object_or_404(Shoe, pk=pk)
    size = request.POST.get('size', '').strip()
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 0

    if size not in shoe.get_sizes_list():
        messages.error(request, 'سایز انتخاب شده معتبر نیست.')
        return redirect('store:shoe_detail', pk=shoe.pk)

    if quantity < 1:
        messages.error(request, 'تعداد باید حداقل ۱ جفت باشد.')
        return redirect('store:shoe_detail', pk=shoe.pk)

    cart = dict(request.session.get('cart', {}))
    key = f'{shoe.pk}:{size}'
    in_cart = get_shoe_cart_qty(cart, shoe.pk)
    if in_cart + quantity > shoe.stock:
        messages.error(request, 'به این تعداد موجودی نداریم.')
        return redirect('store:shoe_detail', pk=shoe.pk)

    cart[key] = int(cart.get(key, 0)) + quantity
    request.session['cart'] = cart
    messages.success(request, f'{shoe.name} (سایز {size}) به سبد خرید اضافه شد.')
    return redirect('store:cart_detail')


def cart_detail(request):
    items, total_price, cart_count = build_cart_context(request.session)
    return render(request, 'store/cart.html', {
        'items': items,
        'total_price': total_price,
        'cart_count': cart_count,
    })


@require_POST
def update_cart(request, key):
    cart = dict(request.session.get('cart', {}))
    if key not in cart:
        return redirect('store:cart_detail')

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        messages.error(request, 'تعداد وارد شده درست نیست.')
        return redirect('store:cart_detail')

    if quantity <= 0:
        cart.pop(key, None)
        request.session['cart'] = cart
        messages.info(request, 'کفش از سبد خرید حذف شد.')
        return redirect('store:cart_detail')

    shoe_id = int(key.split(':', 1)[0])
    shoe = get_object_or_404(Shoe, pk=shoe_id)
    other_qty = get_shoe_cart_qty(cart, shoe.pk, ignore_key=key)
    if other_qty + quantity > shoe.stock:
        messages.error(request, 'به این تعداد موجودی نداریم.')
        return redirect('store:cart_detail')

    cart[key] = quantity
    request.session['cart'] = cart
    messages.success(request, 'سبد خرید تغییر کرد.')
    return redirect('store:cart_detail')


@require_POST
def remove_from_cart(request, key):
    cart = dict(request.session.get('cart', {}))
    if key in cart:
        cart.pop(key)
        request.session['cart'] = cart
        messages.info(request, 'کفش از سبد خرید حذف شد.')
    return redirect('store:cart_detail')


def checkout(request):
    items, total_price, cart_count = build_cart_context(request.session)
    if not items:
        messages.warning(request, 'سبد خرید شما خالی است.')
        return redirect('store:cart_detail')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                needed_by_shoe = {}
                for item in items:
                    sid = item['shoe'].pk
                    needed_by_shoe[sid] = needed_by_shoe.get(sid, 0) + item['quantity']

                for sid, needed in needed_by_shoe.items():
                    shoe = Shoe.objects.get(pk=sid)
                    if shoe.stock < needed:
                        messages.error(request, f'موجودی {shoe.name} کافی نیست.')
                        return redirect('store:cart_detail')

                order = form.save(commit=False)
                order.total_price = total_price
                order.save()

                for item in items:
                    OrderItem.objects.create(
                        order=order,
                        shoe=item['shoe'],
                        size=item['size'],
                        quantity=item['quantity'],
                        price=item['shoe'].price,
                    )

                for sid, needed in needed_by_shoe.items():
                    shoe = Shoe.objects.get(pk=sid)
                    shoe.stock -= needed
                    shoe.save()

            request.session['cart'] = {}
            return redirect('store:order_success', pk=order.pk)
    else:
        form = CheckoutForm()

    return render(request, 'store/checkout.html', {
        'form': form,
        'items': items,
        'total_price': total_price,
        'cart_count': cart_count,
    })


def order_success(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related('items__shoe'), pk=pk)
    _, _, cart_count = build_cart_context(request.session)
    return render(request, 'store/order_success.html', {
        'order': order,
        'cart_count': cart_count,
    })


def sell_shoe(request):
    if request.method == 'POST':
        form = ShoeForm(request.POST)
        if form.is_valid():
            shoe = form.save()
            messages.success(request, f'کفش "{shoe.name}" برای فروش ثبت شد.')
            return redirect('store:sell_shoe')
    else:
        form = ShoeForm()

    shoes = Shoe.objects.select_related('category').all()
    _, _, cart_count = build_cart_context(request.session)
    return render(request, 'store/sell_shoe.html', {
        'form': form,
        'shoes': shoes,
        'cart_count': cart_count,
    })


def edit_shoe(request, pk):
    shoe = get_object_or_404(Shoe, pk=pk)
    if request.method == 'POST':
        form = ShoeForm(request.POST, instance=shoe)
        if form.is_valid():
            form.save()
            messages.success(request, f'مشخصات "{shoe.name}" ویرایش شد.')
            return redirect('store:sell_shoe')
    else:
        form = ShoeForm(instance=shoe)

    _, _, cart_count = build_cart_context(request.session)
    return render(request, 'store/edit_shoe.html', {
        'form': form,
        'shoe': shoe,
        'cart_count': cart_count,
    })


@require_POST
def delete_shoe(request, pk):
    shoe = get_object_or_404(Shoe, pk=pk)
    if OrderItem.objects.filter(shoe=shoe).exists():
        messages.error(request, 'این کفش قبلا در سفارش‌ها ثبت شده و قابل حذف نیست.')
        return redirect('store:sell_shoe')
    name = shoe.name
    shoe.delete()
    messages.info(request, f'کفش "{name}" حذف شد.')
    return redirect('store:sell_shoe')


def sales_list(request):
    orders = Order.objects.prefetch_related('items__shoe').all()
    total_revenue = sum(order.total_price for order in orders)
    _, _, cart_count = build_cart_context(request.session)
    return render(request, 'store/sales_list.html', {
        'orders': orders,
        'total_revenue': total_revenue,
        'cart_count': cart_count,
    })
