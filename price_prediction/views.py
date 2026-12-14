from django.shortcuts import render, redirect
from datetime import datetime
import numpy as np
from sklearn.linear_model import LinearRegression
from .models import Prediction, ContactMessage
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from django.db.models import Avg
from io import BytesIO
import joblib
import os

# ========== LOAD THE TRAINED ML MODEL (robust path) ==========
# Look for the model file in the same directory as this views.py
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'price_model.pkl')
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Please run train_model.py first.")
ml_model = joblib.load(MODEL_PATH)

# ==================== Home ====================
def home(request):
    return render(request, "price_prediction/home.html")

# ==================== Prediction (ML powered) ====================
@login_required
def predict(request):
    result = None
    error = None
    year_price_pairs = []
    years = []
    prices = []
    current_year = None
    future_year = None
    forecast_years = []
    forecast_prices = []
    prediction_id = None
    similar_properties = []
    fair_price_badge = None
    avg_price_same = None

    if request.method == 'POST':
        try:
            # Get form data
            city_tier = request.POST.get('city_tier')
            city_name = request.POST.get('city_name', '').strip()
            area = float(request.POST.get('area'))
            bhk = int(request.POST.get('bhk'))
            bath = int(request.POST.get('bath'))
            current_year = int(request.POST.get('current_year'))
            future_year = int(request.POST.get('future_year'))

            # Validate future year (max 30 years ahead)
            if future_year > current_year + 30:
                error = "Future year cannot be more than 30 years ahead."
                return render(request, 'price_prediction/predict.html', {'error': error})

            # ===== ML PREDICTION (uses only area) =====
            # Get scalar price from model (returns 2D array, we need first element of first row)
            current_price = ml_model.predict([[area]])[0][0]   # ✅ Correct indexing
            current_price = float(current_price)               # Ensure it's a Python float

            growth_rate = 0.08
            years_diff = future_year - current_year
            future_price = current_price * ((1 + growth_rate) ** years_diff)
            result = float(future_price)

            # 20‑year forecast data
            forecast_years = list(range(current_year, current_year + 21))
            forecast_prices = []
            for year in forecast_years:
                year_price = current_price * ((1 + growth_rate) ** (year - current_year))
                forecast_prices.append(float(year_price))

            # Save to database
            saved_prediction = Prediction.objects.create(
                user=request.user,
                city_tier=city_tier,
                city_name=city_name,
                area=area,
                bhk=bhk,
                bathroom=bath,
                current_year=current_year,
                future_year=future_year,
                predicted_price=result
            )
            prediction_id = saved_prediction.id

            # Year‑wise breakdown
            for year in range(current_year, future_year + 1):
                year_price = current_price * ((1 + growth_rate) ** (year - current_year))
                year_price = float(year_price)
                if year == current_year:
                    growth = 0
                else:
                    growth = round(((year_price / current_price) - 1) * 100, 1)
                year_price_pairs.append({
                    'year': year,
                    'price': year_price,
                    'growth': growth
                })
                years.append(year)
                prices.append(year_price)

            # Similar properties
            similar_properties = Prediction.objects.filter(
                city_tier=city_tier,
                bhk=bhk,
                area__range=(area - 200, area + 200),
                user__isnull=False
            ).exclude(id=saved_prediction.id).order_by('-created_at')[:5]

            # Fair price indicator
            avg_price_same = Prediction.objects.filter(
                city_tier=city_tier,
                bhk=bhk
            ).exclude(id=saved_prediction.id).aggregate(Avg('predicted_price'))['predicted_price__avg']

            if avg_price_same:
                avg_price_same = float(avg_price_same)
                diff = result - avg_price_same
                price_diff_percent = round((diff / avg_price_same) * 100, 1)
                if price_diff_percent < -10:
                    fair_price_badge = ('success', 'Below Average – Good Deal', price_diff_percent)
                elif price_diff_percent > 10:
                    fair_price_badge = ('danger', 'Above Average – Overpriced', price_diff_percent)
                else:
                    fair_price_badge = ('info', 'Fair Price – On Market', price_diff_percent)
            else:
                fair_price_badge = None

            print(f"=== Prediction Results ===")
            print(f"City Tier: {city_tier}")
            print(f"City Name: {city_name if city_name else 'Not provided'}")
            print(f"ML predicted current price: ₹{current_price:,.2f}")
            print(f"Final Price (after {growth_rate*100:.0f}% growth): ₹{result:,.2f}")

        except Exception as e:
            error = f"Invalid input: {str(e)}"

    context = {
        'result': result,
        'error': error,
        'year_price_pairs': year_price_pairs,
        'years': years,
        'prices': prices,
        'current_year': current_year,
        'future_year': future_year,
        'forecast_years': forecast_years,
        'forecast_prices': forecast_prices,
        'prediction_id': prediction_id,
        'similar_properties': similar_properties,
        'fair_price_badge': fair_price_badge,
        'avg_price_same': avg_price_same,
    }
    return render(request, 'price_prediction/predict.html', context)

# ==================== PDF Download ====================
def download_pdf(request):
    pred_id = request.GET.get('prediction_id')
    if not pred_id:
        return HttpResponse("No prediction ID provided", status=400)
    prediction = Prediction.objects.get(id=pred_id, user=request.user)

    # Recompute data for PDF using the ML model
    growth_rate = 0.08
    current_price = ml_model.predict([[prediction.area]])[0][0]   # ✅ correct indexing
    current_price = float(current_price)
    year_price_pairs = []
    for year in range(prediction.current_year, prediction.future_year + 1):
        year_price = current_price * ((1 + growth_rate) ** (year - prediction.current_year))
        year_price = float(year_price)
        growth = 0 if year == prediction.current_year else round(((year_price / current_price) - 1) * 100, 1)
        year_price_pairs.append({'year': year, 'price': year_price, 'growth': growth})

    # Generate PDF
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, "REPP – Real Estate Price Prediction Report")
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 80, f"Generated for: {request.user.username}")
    c.drawString(50, height - 100, f"Date: {datetime.now().strftime('%d %B %Y')}")

    y = height - 150
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Property Details")
    c.setFont("Helvetica", 11)
    y -= 25
    c.drawString(50, y, f"City Tier: {prediction.get_city_tier_display()}")
    y -= 20
    c.drawString(50, y, f"City: {prediction.city_name or '—'}")
    y -= 20
    c.drawString(50, y, f"Area: {prediction.area} sq.ft")
    y -= 20
    c.drawString(50, y, f"BHK: {prediction.bhk}")
    y -= 20
    c.drawString(50, y, f"Bathrooms: {prediction.bathroom}")
    y -= 20
    c.drawString(50, y, f"Current Year: {prediction.current_year} → Future Year: {prediction.future_year}")
    y -= 25

    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Prediction Result")
    c.setFont("Helvetica", 11)
    y -= 25
    c.drawString(50, y, f"Predicted Price in {prediction.future_year}: ₹ {prediction.predicted_price:,.2f}")
    y -= 20
    c.drawString(50, y, f"Annual Growth Rate: 8%")
    y -= 40

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Year‑wise Breakdown")
    c.setFont("Helvetica", 9)
    y -= 20
    c.drawString(50, y, "Year")
    c.drawString(120, y, "Price (₹)")
    c.drawString(220, y, "Growth")
    y -= 15
    for pair in year_price_pairs[:15]:
        c.drawString(50, y, str(pair['year']))
        c.drawString(120, y, f"{pair['price']:,.2f}")
        c.drawString(220, y, f"+{pair['growth']}%" if pair['growth'] > 0 else "—")
        y -= 15
        if y < 100:
            c.showPage()
            y = height - 50

    c.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="repp_report.pdf"'
    return response

# ==================== The rest of your views (about, contact, analysis, auth, history, privacy) ====================
def about(request):
    return render(request, "price_prediction/about.html")

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        if not all([name, email, subject, message]):
            messages.error(request, 'Please fill in all fields.')
        else:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            try:
                send_mail(
                    subject=f"Contact Form: {subject}",
                    message=f"From: {name} <{email}>\n\n{message}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=['admin@example.com'],
                    fail_silently=True,
                )
            except:
                pass
            messages.success(request, 'Your message has been sent. We will get back to you soon!')
            return redirect('contact')

    return render(request, 'price_prediction/contact.html')

def analysis(request):
    return render(request, "price_prediction/analysis.html")

def user_login(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'predict')
            return redirect(next_url)
        else:
            error = "Invalid username or password"
    return render(request, 'price_prediction/login.html', {'error': error})

def user_register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('predict')
    else:
        form = UserCreationForm()
    return render(request, 'price_prediction/register.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('home')

@login_required
def my_predictions(request):
    predictions = Prediction.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'price_prediction/my_predictions.html', {'predictions': predictions})

def privacy(request):
    return render(request, 'price_prediction/privacy.html')
@login_required
def compare_cost(request):
    result = None
    error = None

    # Pre‑defined rates per sq.ft (base = Tier 2)
    base_material_rates = {
        'economy': {'cement': 120, 'steel': 180, 'bricks': 80, 'sand': 60, 'labour': 200, 'finishing': 160},
        'standard': {'cement': 180, 'steel': 250, 'bricks': 110, 'sand': 85, 'labour': 280, 'finishing': 250},
        'premium': {'cement': 300, 'steel': 400, 'bricks': 160, 'sand': 120, 'labour': 450, 'finishing': 500},
    }

    tier_factors = {'tier1': 1.4, 'tier2': 1.0, 'tier3': 0.75}

    if request.method == 'POST':
        try:
            city_tier = request.POST.get('city_tier')
            land_area = float(request.POST.get('land_area'))
            built_up_area = float(request.POST.get('built_up_area'))
            quality = request.POST.get('quality')
            floors = int(request.POST.get('floors'))
            ready_made_input = request.POST.get('ready_made_price', '').strip()

            # Land cost (based on tier)
            land_rates = {'tier1': 12000, 'tier2': 6000, 'tier3': 3000}
            land_cost = land_area * land_rates.get(city_tier, 6000)

            # Material & labour cost breakdown
            tier_factor = tier_factors.get(city_tier, 1.0)
            rates = base_material_rates[quality]
            breakdown = {}
            total_material = 0
            for key, rate in rates.items():
                cost = built_up_area * floors * rate * tier_factor
                breakdown[key] = cost
                total_material += cost

            construction_cost = total_material
            total_build_cost = land_cost + construction_cost

            # Ready‑made price
            if ready_made_input:
                ready_made_price = float(ready_made_input)
            else:
                avg_price = Prediction.objects.filter(city_tier=city_tier).aggregate(Avg('predicted_price'))['predicted_price__avg']
                ready_made_price = avg_price if avg_price else 0

            if ready_made_price > 0:
                savings = ready_made_price - total_build_cost
                if savings > total_build_cost * 0.15:
                    recommendation = "✅ Buy ready‑made (15%+ cheaper than building)"
                elif savings < -total_build_cost * 0.15:
                    recommendation = "🏗️ Build your own (15%+ cheaper than buying ready‑made)"
                else:
                    recommendation = "⚖️ Similar cost – decide based on location, time & customisation"
                result = {
                    'land_cost': land_cost,
                    'construction_cost': construction_cost,
                    'total_build_cost': total_build_cost,
                    'ready_made_price': ready_made_price,
                    'savings': savings,
                    'recommendation': recommendation,
                    'breakdown': breakdown,
                    'quality': quality,
                    'floors': floors,
                }
            else:
                error = "Could not auto‑fetch ready‑made price. Please enter manually."

        except Exception as e:
            error = f"Invalid input: {str(e)}"

    context = {
        'result': result,
        'error': error,
    }
    return render(request, 'price_prediction/compare_cost.html', context)
