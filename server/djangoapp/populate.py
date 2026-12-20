from .models import CarMake, CarModel


def initiate():
    cars = [
        ("Toyota", "Camry", "sedan", 2023),
        ("Toyota", "RAV4", "suv", 2022),
        ("Honda", "Civic", "sedan", 2023),
        ("Honda", "CR-V", "suv", 2022),
        ("Ford", "Mustang", "coupe", 2023),
        ("Ford", "F-150", "truck", 2022),
        ("BMW", "X5", "suv", 2023),
        ("BMW", "3 Series", "sedan", 2022),
        ("Tesla", "Model 3", "sedan", 2023),
        ("Tesla", "Model Y", "suv", 2023),
    ]

    for make, name, car_type, year in cars:
        car_make, _ = CarMake.objects.get_or_create(
            name=make,
            defaults={"description": make + " automobiles"}
        )
        CarModel.objects.get_or_create(
            car_make=car_make,
            name=name,
            defaults={
                "type": car_type,
                "year": year,
                "dealer_id": 1
            }
        )
