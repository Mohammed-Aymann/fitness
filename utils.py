from datetime import date
from typing import Optional
import math

def calculate_age(birth_date: date) -> int:
    """Calculate age from birth date."""
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

def calculate_bmi(weight: float, height: float) -> float:
    """Calculate BMI from weight (kg) and height (cm)."""
    height_m = height / 100  # Convert cm to meters
    return round(weight / (height_m ** 2), 2)

def calculate_bmr(weight: float, height: float, age: int, gender: str) -> float:
    """Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation."""
    if gender.lower() == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    return round(bmr, 2)

def calculate_daily_calories(bmr: float, activity_level: str) -> float:
    """Calculate daily calorie needs based on BMR and activity level."""
    activity_multipliers = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "very_active": 1.725,
        "extremely_active": 1.9
    }
    multiplier = activity_multipliers.get(activity_level, 1.2)
    return round(bmr * multiplier, 2)

def calculate_macros(calories: float, goal_type: str) -> dict:
    """Calculate macro distribution based on goal type."""
    macros = {
        "weight_loss": {"protein": 0.3, "carbs": 0.35, "fat": 0.35},
        "weight_gain": {"protein": 0.25, "carbs": 0.45, "fat": 0.3},
        "muscle_gain": {"protein": 0.35, "carbs": 0.35, "fat": 0.3},
        "maintenance": {"protein": 0.25, "carbs": 0.4, "fat": 0.35},
        "endurance": {"protein": 0.2, "carbs": 0.55, "fat": 0.25},
        "strength": {"protein": 0.3, "carbs": 0.4, "fat": 0.3}
    }
    
    ratio = macros.get(goal_type, macros["maintenance"])
    
    return {
        "protein": round((calories * ratio["protein"]) / 4, 2),  # 4 calories per gram
        "carbs": round((calories * ratio["carbs"]) / 4, 2),     # 4 calories per gram
        "fat": round((calories * ratio["fat"]) / 9, 2)          # 9 calories per gram
    }

def calculate_body_fat_category(body_fat: float, gender: str) -> str:
    """Categorize body fat percentage."""
    if gender.lower() == "male":
        if body_fat < 6:
            return "Essential"
        elif body_fat < 14:
            return "Athletic"
        elif body_fat < 18:
            return "Fitness"
        elif body_fat < 25:
            return "Average"
        else:
            return "Obese"
    else:  # female
        if body_fat < 14:
            return "Essential"
        elif body_fat < 21:
            return "Athletic"
        elif body_fat < 25:
            return "Fitness"
        elif body_fat < 32:
            return "Average"
        else:
            return "Obese"

def calculate_ideal_weight_range(height: float, gender: str) -> dict:
    """Calculate ideal weight range based on height and gender."""
    height_m = height / 100
    
    # Using BMI range of 18.5-24.9 for healthy weight
    min_weight = round(18.5 * (height_m ** 2), 1)
    max_weight = round(24.9 * (height_m ** 2), 1)
    
    return {
        "min_weight": min_weight,
        "max_weight": max_weight,
        "unit": "kg"
    }

def calculate_water_intake(weight: float, activity_level: str = "moderate") -> float:
    """Calculate daily water intake recommendation in liters."""
    # Base formula: 35ml per kg of body weight
    base_water = weight * 0.035
    
    # Adjust for activity level
    activity_multipliers = {
        "sedentary": 1.0,
        "light": 1.1,
        "moderate": 1.2,
        "very_active": 1.4,
        "extremely_active": 1.6
    }
    
    multiplier = activity_multipliers.get(activity_level, 1.2)
    return round(base_water * multiplier, 2)

def get_bmi_category(bmi: float) -> str:
    """Get BMI category based on BMI value."""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def calculate_one_rep_max(weight: float, reps: int) -> float:
    """Calculate one-rep max using Brzycki formula."""
    if reps == 1:
        return weight
    return round(weight * (36 / (37 - reps)), 2)

def calculate_training_zones(max_heart_rate: int) -> dict:
    """Calculate heart rate training zones."""
    return {
        "recovery": {
            "min": round(max_heart_rate * 0.5),
            "max": round(max_heart_rate * 0.6),
            "description": "Active recovery and warm-up"
        },
        "aerobic_base": {
            "min": round(max_heart_rate * 0.6),
            "max": round(max_heart_rate * 0.7),
            "description": "Basic aerobic development"
        },
        "aerobic": {
            "min": round(max_heart_rate * 0.7),
            "max": round(max_heart_rate * 0.8),
            "description": "Aerobic fitness development"
        },
        "lactate_threshold": {
            "min": round(max_heart_rate * 0.8),
            "max": round(max_heart_rate * 0.9),
            "description": "Lactate threshold training"
        },
        "vo2_max": {
            "min": round(max_heart_rate * 0.9),
            "max": max_heart_rate,
            "description": "VO2 max and power development"
        }
    }

def estimate_max_heart_rate(age: int) -> int:
    """Estimate maximum heart rate based on age."""
    return 220 - age