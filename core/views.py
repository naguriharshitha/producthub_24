from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from .models import User
from django.contrib import messages
from django.http import JsonResponse
from .models import SalesCall, SalesResponse, Quote
import os
import json
from django.http import JsonResponse
from openpyxl import load_workbook
from django.conf import settings
from datetime import datetime
from .models import Inventory, SalesCall
from django.db.models import F
from .models import Inventory, SalesCall
from .models import Inventory, Order
from django.shortcuts import render, redirect
from django.shortcuts import render
from django.shortcuts import render
from .models import JobQuantity, InternalPO
from django.shortcuts import render
from django.http import HttpResponse
from .models import Job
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
    inventory = Inventory.objects.all().order_by('indoor_model')
    return render(request, 'current_stock.html', {'inventory': inventory})


@login_required
def items_ordered(request):
    orders = Order.objects.select_related('inventory').all().order_by('inventory__indoor_model')

    if request.method == "POST":
        for order in orders:
            qty = request.POST.get(f"qty_{order.id}")
            date = request.POST.get(f"date_{order.id}")

            if qty is not None:
                order.ordered_quantity = int(qty)

            if date:
                order.delivery_date = date

            order.save()

        return redirect('items_ordered')

    return render(request, 'items_ordered.html', {'orders': orders})


@login_required
def product_catalog(request):
    return render(request, 'product_catalog.html')

def generate_quote(request):
    data = json.loads(request.body)

    template_path = os.path.join(settings.BASE_DIR, 'quote_templates', 'template.xlsx')
    wb = load_workbook(template_path)
    ws = wb.active

    # ---------------- HEADER ----------------
    ws['B2'] = data.get("name", "")
    ws['B3'] = data.get("area", "")   # address

    # Auto values
    ws['F2'] = f"Q-{datetime.now().strftime('%Y%m%d%H%M')}"
    ws['F3'] = datetime.now().strftime("%d-%m-%Y")

    # ---------------- ITEMS ----------------
    row_start = 6  # 🔁 adjust based on your template

    series = data.get("series")
    tonnage = data.get("tonnage", {})

    pricing = {
        "G": {"1":58550,"1.5":73000,"1.9":83100},
        "JZ":{"1":48900,"1.5":61600,"1.9":71000},
        "AMZ":{"1":45000,"1.5":54000,"1.9":63000}
    }

    total = 0
    row = row_start

    for ton, qty in tonnage.items():
        qty = int(qty)
        if qty > 0:
            price = pricing[series][ton]
            amount = price * qty

            ws[f"A{row}"] = f"{ton} Ton AC"
            ws[f"B{row}"] = qty
            ws[f"C{row}"] = price
            ws[f"D{row}"] = amount

            total += amount
            row += 1

    # ---------------- CALCULATION ----------------
    discount = float(data.get("discount", 0))
    discount_amt = total * discount / 100

    net = total - discount_amt
    gst = net * 0.18
    grand = net + gst

    # Adjust cells based on your template
    ws['D20'] = total
    ws['D21'] = discount_amt
    ws['D22'] = net
    ws['D23'] = gst
    ws['D24'] = grand

    # ---------------- SAVE FILE ----------------
    filename = f"quote_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    save_path = os.path.join(settings.MEDIA_ROOT, filename)

    wb.save(save_path)

    return JsonResponse({
        "status": "success",
        "file": filename
    })

def confirm_booking(request, call_id):
    call = SalesCall.objects.get(call_id=call_id)

    # Example: assume model is stored in call.tonnage or another field
    model = call.tonnage   # ⚠️ you may change this later

    Inventory.objects.filter(indoor_model=model).update(
        booked=F('booked') + 1
    )

    return HttpResponse("Booking Confirmed & Inventory Updated")



def update_delivery_status(request):
    return render(request, 'update_delivery_status.html')

def check_delivery_status(request):
    return render(request, 'check_delivery_status.html')

def upload_internal_po(request):
    job = None
    error = None

    # SEARCH
    job_number = request.GET.get('job_number')
    if job_number:
        job = Job.objects.filter(
            job_number=job_number,
            payment_status="Paid"
        ).first()

        if not job:
            error = "Job not found or payment not completed."

    # UPLOAD
    if request.method == "POST":
        job_id = request.POST.get('job_id')
        po_number = request.POST.get('po_number')
        po_file = request.FILES.get('po_file')

        if job_id and po_file:
            InternalPO.objects.create(
                job_id=job_id,
                po_number=po_number,
                po_file=po_file
            )
            error = "PO uploaded successfully!"

    return render(request, 'upload_internal_po.html', {
        'job': job,
        'error': error
    })

def search_internal_po(request):
    po_list = None
    error = None

    job_number = request.GET.get('job_number')

    if job_number:
        po_list = InternalPO.objects.filter(job__job_number=job_number)

        if not po_list.exists():
            error = "No PO found for this Job Number."

    return render(request, 'search_internal_po.html', {
        'po_list': po_list,
        'error': error
    })

def finance_dashboard(request):
    return render(request, 'finance_dashboard.html')

def call_a_dashboard(request):
    return render(request, 'call_a_dashboard.html')

def call_b_dashboard(request):
    return render(request, 'call_b_dashboard.html')

def start_call_a(request):
    return render(request, 'chat.html')

def edit_call_a(request):
    return HttpResponse("Edit Call A Page")

def search_quotes(request):
    return HttpResponse("Search Quotes Page")

def start_call_b(request):
    return HttpResponse("Start Call B Page")

def edit_call_b(request):
    return HttpResponse("Edit Call B Page")

def search_ocf(request):
    return HttpResponse("Search OCF Page")

