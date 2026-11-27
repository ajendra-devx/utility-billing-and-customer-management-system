from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum
from datetime import datetime, timedelta, date

from .models import UserAccount, Connection, MeterReading, Bill, Payment, Tariff, Complaint


# ================= HOME =================

def home(request):
    return render(request, "static_pages/home.html")


# ================= USER REGISTER =================

def register(request):

    success = None

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        gender = request.POST.get("gender")
        dob = request.POST.get("dob")
        zone = request.POST.get("zone")

        connections = request.POST.getlist("connection_type")

        if UserAccount.objects.filter(username=username).exists():
            return render(request,"auth/register.html",{
                "error":"Username already exists"
            })

        if dob:
            dob_date = datetime.strptime(dob, "%Y-%m-%d").date()

            if dob_date > date.today():
                return render(request, "auth/register.html", {
                    "error": "Date of birth cannot be in future."
                })
        else:
            return render(request, "auth/register.html", {
                "error": "Date of birth is required."
            })

        user = UserAccount.objects.create(
            username=username,
            password=password,
            email=email,
            phone=phone,
            address=address,
            gender=gender,
            dob=dob,
            role="user",
            zone = zone
        )

        for conn in connections:
            Connection.objects.create(
                user=user,
                connection_type=conn
            )

        success = "Registration successful. Wait for admin approval."

        return redirect("user_login")

    return render(request,"auth/register.html", {
        "success": success,
    })

# ================= STAFF REGISTER =================

def staff_register(request):

    success = None

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        address = request.POST.get("address")

        gender = request.POST.get("gender")
        dob = request.POST.get("dob")

        qualification = ",".join(request.POST.getlist("qualification"))

        if UserAccount.objects.filter(username=username).exists():
            return render(request,"auth/staff_register.html",{
                "error":"Username already exists"
            })

        if dob:
            dob_date = datetime.strptime(dob, "%Y-%m-%d").date()

            if dob_date > date.today():
                return render(request, "auth/register.html", {
                    "error": "Date of birth cannot be in future."
                })
        else:
            return render(request, "auth/register.html", {
                "error": "Date of birth is required."
            })


        UserAccount.objects.create(

            username=username,
            password=password,
            email=email,
            phone=phone,
            address=address,
            gender=gender,
            dob=dob,
            role="staff",
            qualification=qualification,
            is_approved=False
        )

        success = "Registration successful. Wait for admin approval."

        return redirect("staff_login")

    return render(request,"auth/staff_register.html", {
        "success": success,
    })


# ================= LOGIN =================

def staff_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user = UserAccount.objects.get(username=username, password=password, role="staff")

            if not user.is_approved:
                return render(request, "auth/staff_login.html", {
                    "error": "Account awaiting admin approval"
                })

            if not user.is_active_staff:
                return render(request, "auth/user_login.html", {
                "error": "Account blocked by admin"
            })

            request.session["staff_id"] = user.id
            return redirect("staff_dashboard")

        except UserAccount.DoesNotExist:

            return render(request, "auth/staff_login.html", {
                "error": "Invalid staff credentials"
            })

    return render(request, "auth/staff_login.html")


def user_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user = UserAccount.objects.get(username=username, password=password, role="user")

            if not user.is_approved:
                return render(request, "auth/user_login.html", {
                    "error": "Account awaiting admin approval"
                })

            if not user.is_active_staff:
                return render(request, "auth/user_login.html", {
                "error": "Account blocked by admin"
            })

            request.session["user_id"] = user.id
            return redirect("user_dashboard")

        except UserAccount.DoesNotExist:

            return render(request, "auth/user_login.html", {
                "error": "Invalid user credentials"
            })

    return render(request, "auth/user_login.html")


# ================= LOGOUT =================

def logout_view(request):
    request.session.flush()
    return redirect("home")


# ================= USER DASHBOARD =================

from django.shortcuts import render, redirect
from .models import UserAccount, Connection, Bill, Payment


def user_dashboard(request):

    if "user_id" not in request.session:
        return redirect("user_login")

    user = UserAccount.objects.get(id=request.session["user_id"])

    connections = Connection.objects.filter(user=user)

    bills = Bill.objects.filter(connection__user=user)

    payments = Payment.objects.filter(bill__connection__user=user)

    electricity_connections = connections.filter(
        connection_type="electricity"
    ).count()

    water_connections = connections.filter(
        connection_type="water"
    ).count()

    # Last 6 bill consumptions
    recent_consumption = bills.order_by("-bill_date")[:6]

    consumption_units = [
        bill.units for bill in reversed(recent_consumption)
    ]

    consumption_labels = [
        bill.bill_date.strftime("%b") for bill in reversed(recent_consumption)
    ]

    context = {

        "total_connections": connections.count(),

        "total_bills": bills.count(),

        "paid_bills": bills.filter(status="Paid").count(),

        "pending_bills": bills.filter(status="Unpaid").count(),

        "recent_bills": bills.order_by("-bill_date")[:5],

        "recent_payments": payments.order_by("-payment_date")[:5],

        "electricity_connections": electricity_connections,

        "water_connections": water_connections,

        "consumption_units": consumption_units,

        "consumption_labels": consumption_labels,
    }

    return render(
        request,
        "user/user_dashboard.html",
        context
    )

# ================= STAFF DASHBOARD =================

def staff_dashboard(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    total_users = UserAccount.objects.filter(role="user").count()
    total_connections = Connection.objects.count()
    total_bills = Bill.objects.count()

    return render(request,"staff/staff_dashboard.html",{

        "total_users":total_users,
        "total_connections":total_connections,
        "total_bills":total_bills
    })


# ================= ADMIN DASHBOARD =================

from django.db.models import Sum
from django.db.models.functions import ExtractMonth
from django.utils import timezone


def admin_dashboard(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    # ================= BASIC STATS =================

    total_users = UserAccount.objects.filter(role="user").count()

    total_bills = Bill.objects.count()

    paid_bills = Bill.objects.filter(status="Paid").count()

    unpaid_bills = Bill.objects.filter(status="Unpaid").count()

    total_revenue = Bill.objects.filter(status="Paid").aggregate(
        Sum("total")
    )["total__sum"] or 0

    total_pending = Bill.objects.filter(status="Unpaid").aggregate(
        Sum("total")
    )["total__sum"] or 0


    # ================= CONNECTION DISTRIBUTION =================

    electricity_connections = Connection.objects.filter(
        connection_type="electricity"
    ).count()

    water_connections = Connection.objects.filter(
        connection_type="water"
    ).count()


    # ================= RECENT DATA =================

    recent_users = UserAccount.objects.filter(
        role="user"
    ).order_by("-id")[:5]


    recent_payments = Payment.objects.select_related(
        "bill",
        "bill__connection",
        "bill__connection__user"
    ).order_by("-payment_date")[:5]


    recent_bills = Bill.objects.select_related(
        "connection",
        "connection__user"
    ).order_by("-bill_date")[:5]


    # ================= ALERTS =================

    overdue_bills = Bill.objects.filter(
        status="Unpaid",
        due_date__lt=timezone.now().date()
    ).count()

    alerts = []

    if overdue_bills > 0:
        alerts.append(f"{overdue_bills} bills overdue")


    # ================= BILLING TREND (DYNAMIC CHART DATA) =================

    monthly_data = (
        Bill.objects
        .annotate(month=ExtractMonth("bill_date"))
        .values("month")
        .annotate(total_units=Sum("units"))
        .order_by("month")
    )

    months = []
    units = []

    for item in monthly_data:
        months.append(item["month"])
        units.append(item["total_units"])


    # ================= RENDER DASHBOARD =================

    return render(request, "admin_panel/admin_dashboard.html", {

        "total_users": total_users,
        "total_bills": total_bills,
        "paid_bills": paid_bills,
        "unpaid_bills": unpaid_bills,

        "total_revenue": total_revenue,
        "total_pending": total_pending,

        "electricity_connections": electricity_connections,
        "water_connections": water_connections,

        "recent_users": recent_users,
        "recent_payments": recent_payments,
        "recent_bills": recent_bills,

        "alerts": alerts,

        # Dynamic chart data
        "months": months,
        "units": units
    })

# ================= ADD METER READING =================

def add_meter_reading(request):

    if "user_id" not in request.session:
        return redirect("login")

    user = UserAccount.objects.get(id=request.session["user_id"])

    connections = Connection.objects.filter(user=user)

    success = None

    if request.method == "POST":

        connection_id = request.POST.get("connection")
        current = int(request.POST.get("current"))

        connection = Connection.objects.get(id=connection_id)

        last = MeterReading.objects.filter(
            connection=connection
        ).order_by("-id").first()

        previous = last.current_reading if last else 0

        if current <= previous:
            return render(request,"user/add_reading.html",{
                "connections":connections,
                "error":"Reading must be greater than previous"
            })

        units = current - previous

        tariff = Tariff.objects.filter(
            connection_type=connection.connection_type,
            min_units__lte=units,
            max_units__gte=units
        ).first()

        if not tariff:
            return render(request,"user/add_reading.html",{
                "connections":connections,
                "error":"No tariff slab defined"
            })

        amount = units * tariff.rate_per_unit
        gst = amount * 0.18
        total = amount + gst

        MeterReading.objects.create(
            connection=connection,
            previous_reading=previous,
            current_reading=current
        )

        Bill.objects.create(
            connection=connection,
            units=units,
            amount=amount,
            gst=gst,
            total=total
        )

        success = "Meter reading added successfully"

        return redirect("view_bills")

    return render(request,"user/add_reading.html",{
        "connections":connections,
        "success": success,
    })


# ================= VIEW BILLS =================

def view_bills(request):

    if "user_id" not in request.session:
        return redirect("user_login")

    user = UserAccount.objects.get(id=request.session["user_id"])

    bills = Bill.objects.filter(
        connection__user=user
    ).order_by("-bill_date")

    return render(request,"user/view_bills.html",{"bills":bills})


# ================= PAYMENT =================

def make_payment(request,bill_id):

    if "user_id" not in request.session:
        return redirect("user_login")

    bill = Bill.objects.get(id=bill_id)

    if request.method == "POST":

        Payment.objects.create(
            bill=bill,
            payment_mode=request.POST.get("payment_mode")
        )

        bill.status = "Paid"
        bill.save()

        return redirect("view_bills")

    return render(request,"user/make_payment.html",{"bill":bill})


# ================= ADMIN USERS =================

def admin_view_users(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    users = UserAccount.objects.filter(role="user")

    return render(request,"admin_panel/all_users.html",{
        "users":users
    })


def approve_user(request, user_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    user = UserAccount.objects.get(id=user_id)

    user.is_approved = True
    user.save()

    return redirect("admin_users")

def reject_user(request, user_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    user = UserAccount.objects.get(id=user_id)

    user.delete()

    return redirect("admin_users")


# ================= ADMIN BILLS =================

def admin_view_bills(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    bills = Bill.objects.select_related(
        "connection","connection__user"
    ).order_by("-bill_date")

    return render(request,"admin_panel/all_bills.html",{"bills":bills})

# ================= ADMIN VIEW STAFF =================

def admin_view_staff(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    staff = UserAccount.objects.filter(role="staff")

    return render(request,"admin_panel/all_staff.html",{
        "staff":staff
    })


def approve_user(request, user_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    user = UserAccount.objects.get(id=user_id)
    user.is_approved = True
    user.save()

    return redirect("admin_users")


def approve_staff(request, staff_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    staff = UserAccount.objects.get(id=staff_id)
    staff.is_approved = True
    staff.save()

    return redirect("admin_staff")


def search(request):

    query = request.GET.get("q","")

    users = []
    bills = []

    if query:

        users = UserAccount.objects.filter(
            username__icontains=query
        )

        bills = Bill.objects.filter(
            connection__user__username__icontains=query
        )

    return render(request,"search_results.html",{

        "query":query,
        "users":users,
        "bills":bills
    })


def admin_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        if username == "admin" and password == "admin123":

            request.session["admin_id"] = "admin"

            return redirect("admin_dashboard")

        return render(request,"auth/admin_login.html",{
            "error":"Invalid admin credentials"
        })

    return render(request,"auth/admin_login.html")


def payment_history(request):

    if "user_id" not in request.session:
        return redirect("user_login")

    user = UserAccount.objects.get(id=request.session["user_id"])

    payments = Payment.objects.filter(
        bill__connection__user=user
    ).select_related(
        "bill",
        "bill__connection"
    ).order_by("-payment_date")

    return render(request,"user/payment_history.html",{
        "payments":payments
    })


from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table
from django.http import HttpResponse


def generate_invoice(request,bill_id):

    bill = Bill.objects.get(id=bill_id)

    response = HttpResponse(content_type="application/pdf")

    response['Content-Disposition'] = f'attachment; filename="invoice_{bill.id}.pdf"'

    doc = SimpleDocTemplate(response,pagesize=letter)

    data = [

        ["Customer",bill.connection.user.username],
        ["Connection",bill.connection.connection_type],
        ["Units",bill.units],
        ["Amount",bill.amount],
        ["GST",bill.gst],
        ["Total",bill.total],
        ["Status",bill.status]

    ]

    table = Table(data)

    doc.build([table])

    return response


def admin_tariff(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    tariffs = Tariff.objects.all().order_by(
        "connection_type",
        "min_units"
    )

    return render(request,"admin_panel/tariff.html",{
        "tariffs":tariffs
    })


def add_tariff(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    if request.method == "POST":

        connection_type = request.POST.get("connection_type")
        slab_name = request.POST.get("slab_name")
        min_units = request.POST.get("min_units")
        max_units = request.POST.get("max_units")
        rate = request.POST.get("rate_per_unit")

        Tariff.objects.create(

            connection_type=connection_type,
            slab_name=slab_name,
            min_units=min_units,
            max_units=max_units,
            rate_per_unit=rate
        )

        return redirect("admin_tariff")

    return render(request,"admin_panel/add_tariff.html")


def edit_tariff(request,tariff_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    tariff = Tariff.objects.get(id=tariff_id)

    if request.method == "POST":

        tariff.rate_per_unit = request.POST.get("rate_per_unit")
        tariff.save()

        return redirect("admin_tariff")

    return render(request,"admin_panel/edit_tariff.html",{
        "tariff":tariff
    })


def delete_tariff(request,tariff_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    tariff = Tariff.objects.get(id=tariff_id)

    tariff.delete()

    return redirect("admin_tariff")


from django.shortcuts import render, redirect
from .models import Connection, MeterReading, Tariff, Bill

'''
def generate_bill(request):

    # Allow Admin OR Staff
    if "admin_id" not in request.session and "staff_id" not in request.session:
        return redirect("admin_login")

    connections = Connection.objects.select_related("user")

    if request.method == "POST":

        connection_id = request.POST.get("connection")
        current_reading = int(request.POST.get("current_reading"))

        connection = Connection.objects.get(id=connection_id)

        last_reading = MeterReading.objects.filter(
            connection=connection
        ).order_by("-id").first()

        previous_reading = last_reading.current_reading if last_reading else 0

        units = current_reading - previous_reading

        # Prevent wrong reading
        if units < 0:
            messages.error(request, "Current reading cannot be less than previous reading")
            return redirect(request.path)

        # Prevent duplicate monthly bill
        from django.utils import timezone
        today = timezone.now()

        existing_bill = Bill.objects.filter(
            connection=connection,
            bill_date__year=today.year,
            bill_date__month=today.month
        ).exists()

        if existing_bill:
            messages.error(request, "Bill already generated for this month")
            return redirect(request.path)

        # Get tariff slab
        tariff = Tariff.objects.filter(
            connection_type=connection.connection_type,
            min_units__lte=units,
            max_units__gte=units
        ).first()

        if not tariff:
            messages.error(request, "Tariff slab not configured")
            return redirect(request.path)

        amount = units * tariff.rate_per_unit
        gst = amount * 0.18
        total = amount + gst

        # Save meter reading
        MeterReading.objects.create(
            connection=connection,
            previous_reading=previous_reading,
            current_reading=current_reading
        )

        # Save bill
        Bill.objects.create(
            connection=connection,
            units=units,
            amount=amount,
            gst=gst,
            total=total
        )

        messages.success(request, "Bill generated successfully")

        # Redirect based on role
        if "admin_id" in request.session:
            return redirect("admin_bills")
        else:
            return redirect("staff_pending_bills")

    # Use different templates for Admin and Staff
    if "admin_id" in request.session:
        template = "admin_panel/generate_bill.html"
    else:
        template = "staff/generate_bill.html"

    return render(request, template, {"connections": connections})
'''

def generate_bill(request):

    # Allow Admin OR Staff
    if "admin_id" not in request.session and "staff_id" not in request.session:
        return redirect("admin_login")

    connections = Connection.objects.select_related("user")

    success = None
    error = None

    if request.method == "POST":

        connection_id = request.POST.get("connection")
        current_reading = request.POST.get("current_reading")

        if not connection_id or not current_reading:
            error = "All fields are required"
        else:
            current_reading = int(current_reading)
            connection = Connection.objects.get(id=connection_id)

            last_reading = MeterReading.objects.filter(
                connection=connection
            ).order_by("-id").first()

            previous_reading = last_reading.current_reading if last_reading else 0
            units = current_reading - previous_reading

            # ❌ Error: Wrong reading
            if units <= 0:
                error = "Current reading cannot be less than previous reading"

            else:
                # ❌ Prevent duplicate monthly bill
                today = timezone.now()

                existing_bill = Bill.objects.filter(
                    connection=connection,
                    bill_date__year=today.year,
                    bill_date__month=today.month
                ).exists()

                if existing_bill:
                    error = "Bill already generated for this month"

                else:
                    # Get tariff
                    tariff = Tariff.objects.filter(
                        connection_type=connection.connection_type,
                        min_units__lte=units,
                        max_units__gte=units
                    ).first()

                    if not tariff:
                        error = "Tariff slab not configured"

                    else:
                        amount = units * tariff.rate_per_unit
                        gst = amount * 0.18
                        total = amount + gst

                        # Save meter reading
                        MeterReading.objects.create(
                            connection=connection,
                            previous_reading=previous_reading,
                            current_reading=current_reading
                        )

                        # Save bill
                        Bill.objects.create(
                            connection=connection,
                            units=units,
                            amount=amount,
                            gst=gst,
                            total=total
                        )

                        success = "Bill generated successfully"

    # Template selection
    if "admin_id" in request.session:
        template = "admin_panel/generate_bill.html"
    else:
        template = "staff/generate_bill.html"

    return render(request, template, {
        "connections": connections,
        "success": success,
        "error": error
    })

def edit_bill(request,bill_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    bill = Bill.objects.get(id=bill_id)

    if request.method == "POST":

        units = int(request.POST.get("units"))

        tariff = Tariff.objects.filter(
            connection_type=bill.connection.connection_type,
            min_units__lte=units,
            max_units__gte=units
        ).first()

        amount = units * tariff.rate_per_unit
        gst = amount * 0.18
        total = amount + gst

        bill.units = units
        bill.amount = amount
        bill.gst = gst
        bill.total = total
        bill.save()

        return redirect("admin_bills")

    return render(request,"admin_panel/edit_bill.html",{
        "bill":bill
    })

def delete_bill(request,bill_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    bill = Bill.objects.get(id=bill_id)

    bill.delete()

    return redirect("admin_bills")


def forgot_password(request):

    if request.method == "POST":

        username = request.POST.get("username")
        dob = request.POST.get("dob")
        new_password = request.POST.get("password")

        user = UserAccount.objects.filter(
            username=username,
            dob=dob
        ).first()

        if not user:
            return render(request,"auth/forgot_password.html",{
                "error":"Username and DOB do not match"
            })

        # Update password
        user.password = new_password
        user.save()

        return render(request,"auth/forgot_password.html",{
            "success":"Password reset successful",
            "role": user.role
        })

    return render(request,"auth/forgot_password.html")

def my_connections(request):

    if "user_id" not in request.session:
        return redirect("user_login")

    user = UserAccount.objects.get(id=request.session["user_id"])

    connections = Connection.objects.filter(user=user)

    return render(request,"user/my_connections.html",{
        "connections":connections
    })


def add_complaint(request):

    if "user_id" not in request.session:
        return redirect("user_login")

    user = UserAccount.objects.get(id=request.session["user_id"])

    success = None

    if request.method == "POST":

        title = request.POST.get("title")
        description = request.POST.get("description")

        Complaint.objects.create(
            user=user,
            title=title,
            description=description
        )

        success = "Complaint submitted successfully."

        return redirect("my_complaints")

    return render(request,"user/add_complaint.html", {
        "success": success,
    })


def my_complaints(request):

    if "user_id" not in request.session:
        return redirect("user_login")

    user = UserAccount.objects.get(id=request.session["user_id"])

    complaints = Complaint.objects.filter(user=user).order_by("-created_at")

    return render(request,"user/my_complaints.html",{
        "complaints":complaints
    })


def admin_connections(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    connections = Connection.objects.select_related("user")

    return render(request,"admin_panel/connections.html",{
        "connections":connections
    })


def admin_meter_readings(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    readings = MeterReading.objects.select_related(
        "connection","connection__user"
    )

    return render(request,"admin_panel/meter_readings.html",{
        "readings":readings
    })

def admin_complaints(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    complaints = Complaint.objects.select_related("user")

    return render(request,"admin_panel/complaints.html",{
        "complaints":complaints
    })

def update_complaint(request,id):

    complaint = Complaint.objects.get(id=id)

    if request.method == "POST":

        complaint.status = request.POST.get("status")

        complaint.save()

        return redirect("admin_complaints")

    return render(request,"admin_panel/update_complaint.html",{
        "complaint":complaint
    })

from django.db.models import Sum

def admin_reports(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    total_revenue = Bill.objects.filter(status="Paid").aggregate(
        Sum("total")
    )["total__sum"] or 0

    pending_revenue = Bill.objects.filter(status="Unpaid").aggregate(
        Sum("total")
    )["total__sum"] or 0

    return render(request,"admin_panel/reports.html",{
        "total_revenue":total_revenue,
        "pending_revenue":pending_revenue
    })

from django.utils import timezone

def overdue_bills(request):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    overdue = Bill.objects.filter(
        status="Unpaid",
        due_date__lt=timezone.now().date()
    )

    return render(request,"admin_panel/overdue_bills.html",{
        "bills":overdue
    })


def staff_customers(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    staff = UserAccount.objects.get(id=request.session["staff_id"])

    users = UserAccount.objects.filter(
        role="user",
        zone=staff.assigned_area
    )

    return render(request,"staff/customers.html",{
        "users":users
    })

def staff_connections(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    connections = Connection.objects.select_related("user")

    return render(request,"staff/connections.html",{
        "connections":connections
    })

def staff_meter_readings(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    readings = MeterReading.objects.select_related(
        "connection","connection__user"
    )

    return render(request,"staff/meter_readings.html",{
        "readings":readings
    })

def staff_complaints(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    complaints = Complaint.objects.select_related("user")

    return render(request,"staff/complaints.html",{
        "complaints":complaints
    })

def staff_update_complaint(request,id):

    complaint = Complaint.objects.get(id=id)

    if request.method == "POST":

        complaint.status = request.POST.get("status")

        complaint.save()

        return redirect("staff_complaints")

    return render(request,"staff/update_complaint.html",{
        "complaint":complaint
    })

from django.utils import timezone

def staff_pending_bills(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    bills = Bill.objects.filter(status="Unpaid")

    return render(request,"staff/pending_bills.html",{
        "bills":bills
    })

def staff_payments(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    payments = Payment.objects.select_related(
        "bill","bill__connection","bill__connection__user"
    )

    return render(request,"staff/payments.html",{
        "payments":payments
    })

def staff_tariffs(request):

    if "staff_id" not in request.session:
        return redirect("staff_login")

    tariffs = Tariff.objects.all()

    return render(request,"staff/tariffs.html",{
        "tariffs":tariffs
    })


def reject_staff(request, staff_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    staff = UserAccount.objects.get(id=staff_id)

    staff.delete()

    return redirect("admin_staff")




def assign_area(request, staff_id):

    if "admin_id" not in request.session:
        return redirect("admin_login")

    staff = UserAccount.objects.get(id=staff_id)

    if request.method == "POST":

        area = request.POST.get("area")

        staff.assigned_area = area
        staff.save()

        return redirect("admin_staff")

    return render(
        request,
        "admin_panel/assign_area.html",
        {"staff": staff}
    )



def block_user(request, user_id):
    if "admin_id" not in request.session:
        return redirect("admin_login")

    user = UserAccount.objects.get(id=user_id)
    user.is_active_staff = False
    user.save()

    if user.role == "staff":
        return redirect("admin_staff")
    else:
        return redirect("admin_users")


def activate_user(request, user_id):
    if "admin_id" not in request.session:
        return redirect("admin_login")

    user = UserAccount.objects.get(id=user_id)
    user.is_active_staff = True
    user.save()

    if user.role == "staff":
        return redirect("admin_staff")
    else:
        return redirect("admin_users")


def delete_user(request, user_id):
    if "admin_id" not in request.session:
        return redirect("admin_login")

    user = UserAccount.objects.get(id=user_id)
    user.delete()

    if user.role == "staff":
        return redirect("admin_staff")
    else:
        return redirect("admin_users")