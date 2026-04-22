from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from .models import User
from django.contrib import messages
from django.http import JsonResponse
from .models import SalesCall, SalesResponse, Quote
# ================= LOGIN =================

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            # ✅ SUPERUSER → ADMIN
            if user.is_superuser:
                return redirect('admin_dashboard')

            # ✅ ROLE BASED REDIRECT
            if user.category == 'ADMIN':
                return redirect('admin_dashboard')
            elif user.category == 'SALES':
                return redirect('sales_dashboard')
            elif user.category == 'PROCUREMENT':
                return redirect('procurement_dashboard')
            elif user.category == 'FINANCE':
                return redirect('finance_dashboard')
            else:
                return redirect('management_dashboard')

    return render(request, 'login.html')


# ================= ADMIN DASHBOARD =================

@login_required
def admin_dashboard(request):
    # 🔒 ONLY ADMIN / SUPERUSER ACCESS
    if not request.user.is_superuser and request.user.category != 'ADMIN':
        return redirect('login')

    users = User.objects.all()
    return render(request, 'admin_dashboard.html', {'users': users})


# ================= ADD USER =================

@login_required
def add_user(request):
    if request.method == 'POST':
        username = request.POST['username']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('admin_dashboard')

        password = make_password(request.POST['password'])
        category = request.POST['category']
        permission_by = request.POST['permission_by']

        is_staff = True if category == 'ADMIN' else False

        User.objects.create(
            username=username,
            password=password,
            category=category,
            permission_by=permission_by,
            is_staff=is_staff
        )

    return redirect('admin_dashboard')


# ================= DELETE USER =================

@login_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    return redirect('admin_dashboard')


# ================= EDIT USER =================

@login_required
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        user.username = request.POST['username']
        user.category = request.POST['category']
        user.permission_by = request.POST['permission_by']

        if request.POST['password']:
            user.password = make_password(request.POST['password'])

        user.save()
        return redirect('admin_dashboard')

    return render(request, 'edit_user.html', {'user': user})


# ================= OTHER DASHBOARDS =================

@login_required
def sales_dashboard(request):
    return render(request, 'sales_dashboard.html')


@login_required
def procurement_dashboard(request):
    return render(request, 'procurement_dashboard.html')


@login_required
def finance_dashboard(request):
    return render(request, 'finance_dashboard.html')


@login_required
def management_dashboard(request):
    return render(request, 'management_dashboard.html')

# Page with 2 options
@login_required
def new_sales(request):
    return render(request, 'new_sales.html')


# Start call → create new call
@login_required
def start_call(request):
    call = SalesCall.objects.create(user=request.user)
    return redirect(f"/chat/?call_id={call.id}")


# Chat page
@login_required
def chat_view(request):
    call_id = request.GET.get('call_id')
    return render(request, 'chat.html', {'call_id': call_id})


# Save each answer (AJAX)
@login_required
def save_response(request):
    if request.method == "POST":
        call_id = request.POST.get("call_id")
        question = request.POST.get("question")
        answer = request.POST.get("answer")

        call = SalesCall.objects.get(id=call_id)

        SalesResponse.objects.create(
            call=call,
            question=question,
            answer=answer
        )

        return JsonResponse({"status": "ok"})

@login_required
def recent_quotes(request):
    quotes = Quote.objects.filter(call__user=request.user)
    return render(request, 'quotes.html', {'quotes': quotes})

@login_required
def generate_quote(request, call_id):
    call = SalesCall.objects.get(id=call_id)

    responses = call.responses.all()

    # temporary content (we will improve later)
    content = "Generated Quote:\n\n"

    for r in responses:
        content += f"{r.question}: {r.answer}\n"

    quote = Quote.objects.create(
        call=call,
        content=content
    )

    return redirect('recent_quotes')

@login_required
def inventory(request):
    return render(request, 'inventory.html')


@login_required
def current_stock(request):
    return render(request, 'current_stock.html')


@login_required
def items_ordered(request):
    return render(request, 'items_ordered.html')


@login_required
def product_catalog(request):
    return render(request, 'product_catalog.html')