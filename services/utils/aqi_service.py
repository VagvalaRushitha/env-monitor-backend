def calculate_custom_aqi(pm25, pm10):
    if pm25 <= 12:
        return 50
    elif pm25 <= 35:
        return 100
    elif pm25 <= 55:
        return 150
    elif pm25 <= 150:
        return 250
    else:
        return 350
