import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import CarbonData
from django.contrib import messages

def index(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def register_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        if not u or not p:
            messages.error(request, 'Please fill in all fields.')
        elif User.objects.filter(username=u).exists():
            messages.error(request, 'Username already exists')
        else:
            user = User.objects.create_user(username=u, password=p)
            login(request, user)
            return redirect('dashboard')
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('index')

@login_required(login_url='login')
def dashboard(request):
    if request.method == 'POST':
        try:
            travel_km = float(request.POST.get('travel', 0))
            vehicle_type = request.POST.get('vehicle', 'public')
            energy_kwh = float(request.POST.get('energy', 0))
            diet_type = request.POST.get('diet', 'veg')

            # Travel: car -> 0.21, bike -> 0.1, public -> 0.05
            travel_factor = 0.21 if vehicle_type == 'car' else 0.1 if vehicle_type == 'bike' else 0.05
            carbon_travel = travel_km * travel_factor

            # Energy: 0.5 kg CO2 per kWh
            carbon_energy = energy_kwh * 0.5

            # Diet: vegetarian -> 1.5 kg/day (10.5/week), non-veg -> 3 kg/day (21/week)
            diet_factor = (1.5 * 7) if diet_type == 'veg' else (3.0 * 7)
            
            total_carbon = carbon_travel + carbon_energy + diet_factor
            total_carbon = round(total_carbon, 2)

            CarbonData.objects.create(
                user=request.user,
                travel_km=travel_km,
                energy_kwh=energy_kwh,
                diet_type=diet_type,
                carbon_result=total_carbon
            )
            return redirect('dashboard')
        except ValueError:
            messages.error(request, 'Invalid input values. Please enter numbers.')

    history = CarbonData.objects.filter(user=request.user).order_by('-date')
    latest = history.first()
    
    tips = []
    category = "Low"
    if latest:
        if latest.carbon_result < 50:
            category = "Low"
            tips = ["Maintain your eco-friendly lifestyle!", "Keep using renewable energy when possible.", "Spread awareness in your community."]
        elif latest.carbon_result <= 150:
            category = "Medium"
            tips = ["Try to reduce your personal vehicle usage.", "Switch to LED appliances to save energy.", "Consider reducing meat consumption."]
        else:
            category = "High"
            tips = ["Use public transport more often.", "Look into installing solar panels or using green energy providers.", "Avoid food waste.", "Try carpooling.", "Consider shifting to a plant-based diet."]

    history_list = list(history)[::-1] # chronological
    
    context = {
        'history': history,
        'latest': latest,
        'tips': tips,
        'category': category,
        'history_dates': [h.date.strftime("%b %d") for h in history_list],
        'history_values': [float(h.carbon_result) for h in history_list],
    }
    return render(request, 'dashboard.html', context)

def chatbot_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_input = data.get('message', '').lower()
            
            reply = "I'm a simple rule-based eco assistant. Try asking me about 'reduce carbon', 'energy saving', or 'transport'."
            
            if 'reduce carbon' in user_input or 'footprint' in user_input or 'reduce' in user_input:
                reply = "To reduce your carbon footprint, focus on using public transport, reducing meat intake, and saving electricity at home."
            elif 'energy' in user_input or 'electricity' in user_input or 'power' in user_input:
                reply = "Switch to LED bulbs, unplug devices when not in use, and consider using solar or renewable energy if available."
            elif 'transport' in user_input or 'travel' in user_input or 'car' in user_input or 'bike' in user_input:
                reply = "Opt for public transport like trains and buses, carpool with friends, or switch to a bicycle for short distances."
            elif 'diet' in user_input or 'food' in user_input or 'meat' in user_input or 'veg' in user_input:
                reply = "A plant-based diet generates fewer emissions. Try adopting 'Meatless Mondays' and buy locally sourced ingredients."

            return JsonResponse({'reply': reply})
        except Exception:
            return JsonResponse({'reply': "Error processing your request."}, status=400)
    return JsonResponse({'error': 'Invalid request method'}, status=400)
