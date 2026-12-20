# Uncomment the required imports before adding the code

# from django.shortcuts import render
# from django.http import HttpResponseRedirect, HttpResponse
# from django.contrib.auth.models import User
# from django.shortcuts import get_object_or_404, render, redirect
# from django.contrib.auth import logout
# from django.contrib import messages
# from datetime import datetime

import json
import logging
from urllib.parse import quote

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from requests.exceptions import RequestException

from .models import CarModel
from .restapis import analyze_review_sentiments, get_request, post_review

# from .populate import initiate


# Get an instance of a logger
logger = logging.getLogger(__name__)


# Create your views here.

# Create a `login_request` view to handle sign in request
@csrf_exempt
def login_user(request):
    # Get username and password from request.POST dictionary
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']
    # Try to check if provide credential can be authenticated
    user = authenticate(username=username, password=password)
    data = {"userName": username}
    if user is not None:
        # If user is valid, call login method to login current user
        login(request, user)
        data = {"userName": username, "status": "Authenticated"}
    return JsonResponse(data)

# Create a `logout_request` view to handle sign out request
# def logout_request(request):
# ...

# Create a `registration` view to handle sign up request
# @csrf_exempt
# def registration(request):
# ...

# # Update the `get_dealerships` view to render the index page with
# a list of dealerships
# def get_dealerships(request):
# ...

# Create a `get_dealer_reviews` view to render the reviews of a dealer
# def get_dealer_reviews(request,dealer_id):
# ...

# Create a `get_dealer_details` view to render the dealer details
# def get_dealer_details(request, dealer_id):
# ...

# Create a `add_review` view to submit a review
# def add_review(request):
# ...


def logout_request(request):
    logout(request)
    return JsonResponse({"status": 200})


@csrf_exempt
def registration(request):
    if request.method != "POST":
        return JsonResponse({"status": 405}, status=405)

    try:
        data = json.loads(request.body)
        username = data.get("userName", data.get("username", ""))
        password = data.get("password", "")

        if not username or not password:
            return JsonResponse(
                {"status": 400, "message": "Missing credentials"})

        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=data.get("firstName", ""),
            last_name=data.get("lastName", ""),
            email=data.get("email", "")
        )

        login(request, user)
        return JsonResponse({
            "userName": username,
            "status": "Authenticated"
        })

    except IntegrityError:
        return JsonResponse(
            {"status": 400, "message": "Username already exists"})
    except (ValueError, TypeError):
        return JsonResponse({"status": 400, "message": "Invalid data"})


def get_dealerships(request, state="All"):
    try:
        endpoint = "/fetchDealers"
        if state.lower() != "all":
            endpoint += "/" + quote(state, safe="")

        dealers = get_request(endpoint)
        return JsonResponse({"status": 200, "dealers": dealers})
    except RequestException:
        return JsonResponse({"status": 502, "dealers": []}, status=502)


def get_dealer_details(request, dealer_id):
    try:
        dealer = get_request(f"/fetchDealer/{dealer_id}")
        return JsonResponse({"status": 200, "dealer": dealer})
    except RequestException:
        return JsonResponse({"status": 502, "dealer": []}, status=502)


def get_dealer_reviews(request, dealer_id):
    try:
        reviews = get_request(f"/fetchReviews/dealer/{dealer_id}")

        for review in reviews:
            try:
                result = analyze_review_sentiments(review["review"])
                review["sentiment"] = result.get("sentiment", "neutral")
            except RequestException:
                review["sentiment"] = "unknown"

        return JsonResponse({"status": 200, "reviews": reviews})
    except RequestException:
        return JsonResponse({"status": 502, "reviews": []}, status=502)


def get_cars(request):
    cars = [
        {
            "id": car.id,
            "CarMake": car.car_make.name,
            "CarModel": car.name,
            "name": car.name,
            "car_make": car.car_make.name,
            "year": car.year,
            "type": car.type,
            "dealer_id": car.dealer_id
        }
        for car in CarModel.objects.select_related("car_make").all()
    ]

    return JsonResponse({"status": 200, "CarModels": cars})


@csrf_exempt
def add_review(request):
    if request.method != "POST":
        return JsonResponse({"status": 405}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"status": 401}, status=401)

    try:
        data = json.loads(request.body)
        data["name"] = request.user.username
        result = post_review(data)
        return JsonResponse({"status": 200, "review": result})
    except (ValueError, TypeError):
        return JsonResponse({"status": 400}, status=400)
    except RequestException:
        return JsonResponse({"status": 502}, status=502)
