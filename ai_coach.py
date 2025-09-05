from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional, Dict, Any
from datetime import date, datetime, timedelta
import json

from models import *
from auth import get_current_user, require_client, require_trainer
from database import (
    client_profiles_collection,
    body_measurements_collection,
    fitness_goals_collection,
    workout_programs_collection,
    exercises_collection,
    meal_plans_collection,
    nutrition_logs_collection
)
from utils import *

router = APIRouter(prefix="/ai-coach", tags=["AI Coach"])

@router.post("/generate-workout-program")
async def generate_workout_program(
    client_id: str,
    duration_weeks: int = 8,
    workouts_per_week: int = 3,
    current_user: dict = Depends(require_trainer)
):
    """Generate AI-powered workout program for client."""
    
    # Get client profile and data
    client_profile = await client_profiles_collection.find_one({"user_id": client_id})
    if not client_profile:
        raise HTTPException(status_code=404, detail="Client profile not found")
    
    # Get latest body measurements
    latest_measurements = await body_measurements_collection.find_one(
        {"client_id": client_id},
        sort=[("date", -1)]
    )
    
    # Get fitness goals
    goals = await fitness_goals_collection.find(
        {"client_id": client_id, "is_achieved": False}
    ).to_list(10)
    
    # Get available exercises
    exercises = await exercises_collection.find().to_list(200)
    
    # AI logic for program generation
    program_data = _generate_ai_program(
        client_profile, latest_measurements, goals, exercises,
        duration_weeks, workouts_per_week
    )
    
    # Create workout program
    workout_program = WorkoutProgram(
        name=f"AI Generated Program - {datetime.now().strftime('%Y-%m-%d')}",
        description=program_data["description"],
        trainer_id=current_user["user_id"],
        client_id=client_id,
        duration_weeks=duration_weeks,
        workouts_per_week=workouts_per_week,
        goal_type=program_data["goal_type"],
        difficulty_level=program_data["difficulty_level"],
        exercises=program_data["exercises"]
    )
    
    await workout_programs_collection.insert_one(workout_program.dict())
    
    return {
        "program": workout_program,
        "ai_recommendations": program_data["recommendations"],
        "expected_outcomes": program_data["expected_outcomes"]
    }

@router.post("/generate-meal-plan")
async def generate_meal_plan(
    client_id: str,
    duration_days: int = 7,
    current_user: dict = Depends(require_trainer)
):
    """Generate AI-powered meal plan for client."""
    
    # Get client data
    client_profile = await client_profiles_collection.find_one({"user_id": client_id})
    if not client_profile:
        raise HTTPException(status_code=404, detail="Client profile not found")
    
    latest_measurements = await body_measurements_collection.find_one(
        {"client_id": client_id},
        sort=[("date", -1)]
    )
    
    goals = await fitness_goals_collection.find(
        {"client_id": client_id, "is_achieved": False}
    ).to_list(10)
    
    # Calculate nutritional needs
    if client_profile.get("date_of_birth") and latest_measurements:
        age = calculate_age(client_profile["date_of_birth"])
        weight = latest_measurements.get("weight", 70)
        height = client_profile.get("height", 170)
        gender = client_profile.get("gender", "male")
        activity_level = client_profile.get("activity_level", "moderate")
        
        bmr = calculate_bmr(weight, height, age, gender)
        daily_calories = calculate_daily_calories(bmr, activity_level)
        
        # Adjust for goals
        primary_goal = goals[0]["goal_type"] if goals else "maintenance"
        if primary_goal == "weight_loss":
            daily_calories *= 0.85  # 15% deficit
        elif primary_goal == "weight_gain":
            daily_calories *= 1.15  # 15% surplus
        
        macros = calculate_macros(daily_calories, primary_goal)
    else:
        daily_calories = 2000  # Default
        macros = {"protein": 150, "carbs": 200, "fat": 67}
    
    # Generate meal plan
    meal_plan_data = _generate_ai_meal_plan(
        daily_calories, macros, duration_days, client_profile
    )
    
    meal_plan = MealPlan(
        name=f"AI Generated Meal Plan - {datetime.now().strftime('%Y-%m-%d')}",
        client_id=client_id,
        trainer_id=current_user["user_id"],
        target_calories=int(daily_calories),
        target_protein=int(macros["protein"]),
        target_carbs=int(macros["carbs"]),
        target_fat=int(macros["fat"]),
        meals=meal_plan_data["meals"],
        start_date=date.today(),
        end_date=date.today() + timedelta(days=duration_days-1),
        notes=meal_plan_data["notes"]
    )
    
    await meal_plans_collection.insert_one(meal_plan.dict())
    
    return {
        "meal_plan": meal_plan,
        "nutritional_analysis": meal_plan_data["analysis"],
        "ai_recommendations": meal_plan_data["recommendations"]
    }

@router.get("/health-insights/{client_id}")
async def get_health_insights(
    client_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get AI-powered health insights for client."""
    
    # Check permissions
    if (current_user["role"] == "client" and current_user["user_id"] != client_id):
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Gather client data
    client_profile = await client_profiles_collection.find_one({"user_id": client_id})
    
    # Get recent measurements (last 3 months)
    measurements = await body_measurements_collection.find({
        "client_id": client_id,
        "date": {"$gte": date.today() - timedelta(days=90)}
    }).sort("date", 1).to_list(100)
    
    # Get recent nutrition logs
    nutrition_logs = await nutrition_logs_collection.find({
        "client_id": client_id,
        "date": {"$gte": date.today() - timedelta(days=30)}
    }).sort("date", 1).to_list(100)
    
    # Generate insights
    insights = _generate_health_insights(client_profile, measurements, nutrition_logs)
    
    return insights

@router.post("/exercise-recommendations")
async def get_exercise_recommendations(
    target_muscle_groups: List[str],
    difficulty_level: int = 3,
    equipment_available: Optional[List[str]] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get AI-powered exercise recommendations."""
    
    query = {
        "muscle_groups": {"$in": target_muscle_groups},
        "difficulty_level": {"$lte": difficulty_level}
    }
    
    if equipment_available:
        query["$or"] = [
            {"equipment_needed": {"$in": equipment_available}},
            {"equipment_needed": {"$size": 0}}  # Bodyweight exercises
        ]
    
    exercises = await exercises_collection.find(query).to_list(50)
    
    # AI scoring and ranking
    recommended_exercises = _rank_exercises_ai(
        exercises, target_muscle_groups, difficulty_level
    )
    
    return {
        "recommended_exercises": recommended_exercises[:10],
        "total_available": len(exercises),
        "criteria": {
            "target_muscle_groups": target_muscle_groups,
            "difficulty_level": difficulty_level,
            "equipment_available": equipment_available
        }
    }

# Helper functions for AI logic
def _generate_ai_program(client_profile, measurements, goals, exercises, duration_weeks, workouts_per_week):
    """AI logic for generating workout programs."""
    
    # Determine primary goal
    primary_goal = goals[0]["goal_type"] if goals else "maintenance"
    
    # Set difficulty based on experience (could be in profile)
    difficulty_level = 2  # Default beginner-intermediate
    
    # Filter exercises based on goal and difficulty
    if primary_goal in ["weight_loss", "endurance"]:
        focus_types = ["cardio", "strength"]
        description = "Fat burning and cardiovascular health program"
    elif primary_goal in ["muscle_gain", "strength"]:
        focus_types = ["strength"]
        description = "Muscle building and strength development program"
    else:
        focus_types = ["strength", "cardio", "flexibility"]
        description = "Balanced fitness maintenance program"
    
    suitable_exercises = [
        e for e in exercises 
        if e["exercise_type"] in focus_types and 
        e.get("difficulty_level", 1) <= difficulty_level + 1
    ]
    
    # Create workout structure
    workout_exercises = []
    exercises_per_workout = min(8, len(suitable_exercises))
    
    for i in range(workouts_per_week):
        workout_day = {
            "day": i + 1,
            "name": f"Workout Day {i + 1}",
            "exercises": []
        }
        
        # Select exercises for this day
        day_exercises = suitable_exercises[i*exercises_per_workout:(i+1)*exercises_per_workout]
        
        for exercise in day_exercises:
            workout_exercise = {
                "exercise_id": exercise["id"],
                "name": exercise["name"],
                "sets": 3 if exercise["exercise_type"] == "strength" else 1,
                "reps": "8-12" if exercise["exercise_type"] == "strength" else "30 min",
                "rest_seconds": 60 if exercise["exercise_type"] == "strength" else 30,
                "notes": f"Focus on proper form. {exercise.get('instructions', [''])[0] if exercise.get('instructions') else ''}"
            }
            workout_day["exercises"].append(workout_exercise)
        
        workout_exercises.append(workout_day)
    
    return {
        "goal_type": primary_goal,
        "difficulty_level": difficulty_level,
        "description": description,
        "exercises": workout_exercises,
        "recommendations": [
            "Start with lighter weights and focus on form",
            "Gradually increase intensity each week",
            "Ensure adequate rest between workouts",
            "Stay hydrated and maintain proper nutrition"
        ],
        "expected_outcomes": [
            f"Improved fitness level within {duration_weeks} weeks",
            "Better strength and endurance",
            "Enhanced body composition",
            "Increased energy and well-being"
        ]
    }

def _generate_ai_meal_plan(daily_calories, macros, duration_days, client_profile):
    """AI logic for generating meal plans."""
    
    # Sample meal structure (this would be more sophisticated with a real food database)
    sample_meals = {
        "breakfast": [
            {"name": "Oatmeal with berries", "calories": 300, "protein": 12, "carbs": 45, "fat": 8},
            {"name": "Greek yogurt with nuts", "calories": 250, "protein": 20, "carbs": 15, "fat": 12},
            {"name": "Eggs with whole grain toast", "calories": 350, "protein": 25, "carbs": 30, "fat": 15}
        ],
        "lunch": [
            {"name": "Grilled chicken salad", "calories": 400, "protein": 35, "carbs": 20, "fat": 20},
            {"name": "Turkey wrap with vegetables", "calories": 450, "protein": 30, "carbs": 40, "fat": 18},
            {"name": "Quinoa bowl with vegetables", "calories": 380, "protein": 15, "carbs": 50, "fat": 15}
        ],
        "dinner": [
            {"name": "Baked salmon with sweet potato", "calories": 500, "protein": 40, "carbs": 35, "fat": 20},
            {"name": "Lean beef with brown rice", "calories": 550, "protein": 45, "carbs": 40, "fat": 22},
            {"name": "Tofu stir-fry with vegetables", "calories": 400, "protein": 25, "carbs": 30, "fat": 20}
        ],
        "snacks": [
            {"name": "Apple with almond butter", "calories": 200, "protein": 8, "carbs": 25, "fat": 12},
            {"name": "Protein shake", "calories": 150, "protein": 25, "carbs": 5, "fat": 3},
            {"name": "Mixed nuts", "calories": 180, "protein": 6, "carbs": 8, "fat": 16}
        ]
    }
    
    # Generate daily meal plans
    meal_plan_days = []
    for day in range(duration_days):
        daily_meals = {
            "day": day + 1,
            "date": (date.today() + timedelta(days=day)).isoformat(),
            "meals": {
                "breakfast": sample_meals["breakfast"][day % len(sample_meals["breakfast"])],
                "lunch": sample_meals["lunch"][day % len(sample_meals["lunch"])],
                "dinner": sample_meals["dinner"][day % len(sample_meals["dinner"])],
                "snacks": [sample_meals["snacks"][day % len(sample_meals["snacks"])]]
            }
        }
        meal_plan_days.append(daily_meals)
    
    return {
        "meals": meal_plan_days,
        "analysis": {
            "average_daily_calories": daily_calories,
            "protein_target": macros["protein"],
            "carbs_target": macros["carbs"],
            "fat_target": macros["fat"]
        },
        "recommendations": [
            "Drink plenty of water throughout the day",
            "Eat meals at consistent times",
            "Adjust portion sizes based on hunger and activity",
            "Include variety in your food choices"
        ],
        "notes": "This meal plan is generated based on your goals and nutritional needs. Adjust portions as needed."
    }

def _generate_health_insights(client_profile, measurements, nutrition_logs):
    """AI logic for health insights."""
    
    insights = {
        "overall_health_score": 7.5,  # Out of 10
        "trends": {},
        "recommendations": [],
        "alerts": [],
        "achievements": []
    }
    
    # Analyze measurement trends
    if len(measurements) >= 2:
        latest = measurements[-1]
        previous = measurements[0]
        
        if latest.get("weight") and previous.get("weight"):
            weight_change = latest["weight"] - previous["weight"]
            insights["trends"]["weight"] = {
                "change": round(weight_change, 2),
                "direction": "increasing" if weight_change > 0 else "decreasing" if weight_change < 0 else "stable",
                "percentage": round((weight_change / previous["weight"]) * 100, 2)
            }
            
            if abs(weight_change) > 5:
                insights["alerts"].append(f"Significant weight change detected: {weight_change:+.1f} kg")
    
    # Analyze nutrition consistency
    if nutrition_logs:
        avg_calories = sum(log.get("total_calories", 0) for log in nutrition_logs) / len(nutrition_logs)
        consistency_score = len([log for log in nutrition_logs if log.get("total_calories", 0) > 0]) / len(nutrition_logs)
        
        insights["trends"]["nutrition"] = {
            "average_daily_calories": round(avg_calories, 0),
            "logging_consistency": round(consistency_score * 100, 1),
            "days_tracked": len(nutrition_logs)
        }
        
        if consistency_score > 0.8:
            insights["achievements"].append("Excellent nutrition tracking consistency!")
    
    # Generate recommendations
    insights["recommendations"].extend([
        "Continue tracking your progress regularly",
        "Maintain consistent meal timing",
        "Consider adding more variety to your workouts",
        "Ensure adequate sleep for recovery"
    ])
    
    return insights

def _rank_exercises_ai(exercises, target_muscles, difficulty_level):
    """AI ranking of exercises based on effectiveness."""
    
    ranked_exercises = []
    
    for exercise in exercises:
        score = 0
        
        # Score based on muscle group relevance
        exercise_muscles = set(exercise.get("muscle_groups", []))
        target_muscles_set = set(target_muscles)
        muscle_overlap = len(exercise_muscles.intersection(target_muscles_set))
        score += muscle_overlap * 10
        
        # Score based on difficulty appropriateness
        ex_difficulty = exercise.get("difficulty_level", 3)
        if ex_difficulty == difficulty_level:
            score += 5
        elif abs(ex_difficulty - difficulty_level) == 1:
            score += 3
        
        # Boost compound movements
        if len(exercise_muscles) > 2:
            score += 5
        
        ranked_exercises.append({
            "exercise": exercise,
            "relevance_score": score,
            "muscle_groups_matched": list(exercise_muscles.intersection(target_muscles_set))
        })
    
    # Sort by score
    ranked_exercises.sort(key=lambda x: x["relevance_score"], reverse=True)
    
    return ranked_exercises