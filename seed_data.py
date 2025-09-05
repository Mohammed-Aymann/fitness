"""
Seed data script to populate the database with sample data for testing.
Run this script to add sample users, exercises, and other data.
"""

import asyncio
from datetime import date, datetime, timedelta
from database import *
from models import *
from auth import get_password_hash

async def seed_exercises():
    """Add sample exercises to the database."""
    sample_exercises = [
        {
            "name": "Push-ups",
            "description": "Classic bodyweight chest exercise",
            "exercise_type": "strength",
            "muscle_groups": ["chest", "shoulders", "triceps"],
            "equipment_needed": [],
            "difficulty_level": 2,
            "instructions": [
                "Start in plank position with hands shoulder-width apart",
                "Lower body until chest nearly touches floor",
                "Push back up to starting position"
            ]
        },
        {
            "name": "Squats",
            "description": "Fundamental lower body exercise",
            "exercise_type": "strength",
            "muscle_groups": ["quadriceps", "glutes", "hamstrings"],
            "equipment_needed": [],
            "difficulty_level": 2,
            "instructions": [
                "Stand with feet shoulder-width apart",
                "Lower body as if sitting back into a chair",
                "Keep chest up and knees behind toes",
                "Return to standing position"
            ]
        },
        {
            "name": "Running",
            "description": "Cardiovascular endurance exercise",
            "exercise_type": "cardio",
            "muscle_groups": ["legs", "core"],
            "equipment_needed": ["running shoes"],
            "difficulty_level": 2,
            "instructions": [
                "Start with 5-minute warm-up walk",
                "Maintain steady pace throughout run",
                "Focus on proper breathing",
                "Cool down with 5-minute walk"
            ]
        },
        {
            "name": "Plank",
            "description": "Core stability exercise",
            "exercise_type": "strength",
            "muscle_groups": ["core", "shoulders"],
            "equipment_needed": [],
            "difficulty_level": 2,
            "instructions": [
                "Start in push-up position",
                "Rest on forearms instead of hands",
                "Keep body in straight line",
                "Hold position for specified time"
            ]
        },
        {
            "name": "Deadlift",
            "description": "Compound strength exercise",
            "exercise_type": "strength",
            "muscle_groups": ["hamstrings", "glutes", "back", "core"],
            "equipment_needed": ["barbell", "weights"],
            "difficulty_level": 4,
            "instructions": [
                "Stand with feet hip-width apart",
                "Grip barbell with hands outside legs",
                "Keep back straight and chest up",
                "Lift by extending hips and knees",
                "Lower bar back to ground with control"
            ]
        },
        {
            "name": "Bench Press",
            "description": "Upper body strength exercise",
            "exercise_type": "strength",
            "muscle_groups": ["chest", "shoulders", "triceps"],
            "equipment_needed": ["barbell", "bench", "weights"],
            "difficulty_level": 3,
            "instructions": [
                "Lie on bench with feet flat on floor",
                "Grip barbell slightly wider than shoulders",
                "Lower bar to chest with control",
                "Press bar back up to starting position"
            ]
        },
        {
            "name": "Pull-ups",
            "description": "Upper body pulling exercise",
            "exercise_type": "strength",
            "muscle_groups": ["back", "biceps"],
            "equipment_needed": ["pull-up bar"],
            "difficulty_level": 4,
            "instructions": [
                "Hang from bar with palms facing away",
                "Pull body up until chin clears bar",
                "Lower with control to starting position"
            ]
        },
        {
            "name": "Burpees",
            "description": "Full body conditioning exercise",
            "exercise_type": "cardio",
            "muscle_groups": ["full body"],
            "equipment_needed": [],
            "difficulty_level": 4,
            "instructions": [
                "Start standing, then squat down",
                "Place hands on ground, jump feet back to plank",
                "Do a push-up, then jump feet to hands",
                "Jump up with arms overhead"
            ]
        },
        {
            "name": "Lunges",
            "description": "Unilateral leg exercise",
            "exercise_type": "strength",
            "muscle_groups": ["quadriceps", "glutes", "hamstrings"],
            "equipment_needed": [],
            "difficulty_level": 2,
            "instructions": [
                "Step forward into lunge position",
                "Lower back knee toward ground",
                "Keep front knee over ankle",
                "Push back to starting position"
            ]
        },
        {
            "name": "Cycling",
            "description": "Low-impact cardio exercise",
            "exercise_type": "cardio",
            "muscle_groups": ["legs", "core"],
            "equipment_needed": ["bicycle"],
            "difficulty_level": 2,
            "instructions": [
                "Start with easy pace for warm-up",
                "Maintain steady cadence",
                "Adjust resistance as needed",
                "Cool down with easy pace"
            ]
        }
    ]
    
    for exercise_data in sample_exercises:
        exercise = Exercise(**exercise_data)
        existing = await exercises_collection.find_one({"name": exercise.name})
        if not existing:
            await exercises_collection.insert_one(exercise.dict())
            print(f"Added exercise: {exercise.name}")

async def seed_foods():
    """Add sample foods to the database."""
    sample_foods = [
        {
            "name": "Chicken Breast",
            "brand": "Generic",
            "calories_per_100g": 165,
            "protein_per_100g": 31,
            "carbs_per_100g": 0,
            "fat_per_100g": 3.6,
            "category": "Meat"
        },
        {
            "name": "Brown Rice",
            "brand": "Generic",
            "calories_per_100g": 123,
            "protein_per_100g": 2.6,
            "carbs_per_100g": 23,
            "fat_per_100g": 0.9,
            "category": "Grains"
        },
        {
            "name": "Broccoli",
            "brand": "Generic",
            "calories_per_100g": 34,
            "protein_per_100g": 2.8,
            "carbs_per_100g": 7,
            "fat_per_100g": 0.4,
            "category": "Vegetables"
        },
        {
            "name": "Salmon",
            "brand": "Generic",
            "calories_per_100g": 208,
            "protein_per_100g": 25,
            "carbs_per_100g": 0,
            "fat_per_100g": 12,
            "category": "Fish"
        },
        {
            "name": "Sweet Potato",
            "brand": "Generic",
            "calories_per_100g": 86,
            "protein_per_100g": 1.6,
            "carbs_per_100g": 20,
            "fat_per_100g": 0.1,
            "category": "Vegetables"
        },
        {
            "name": "Greek Yogurt",
            "brand": "Generic",
            "calories_per_100g": 97,
            "protein_per_100g": 10,
            "carbs_per_100g": 3.6,
            "fat_per_100g": 5,
            "category": "Dairy"
        },
        {
            "name": "Oats",
            "brand": "Generic",
            "calories_per_100g": 389,
            "protein_per_100g": 16.9,
            "carbs_per_100g": 66,
            "fat_per_100g": 6.9,
            "category": "Grains"
        },
        {
            "name": "Eggs",
            "brand": "Generic",
            "calories_per_100g": 155,
            "protein_per_100g": 13,
            "carbs_per_100g": 1.1,
            "fat_per_100g": 11,
            "category": "Protein"
        },
        {
            "name": "Banana",
            "brand": "Generic",
            "calories_per_100g": 89,
            "protein_per_100g": 1.1,
            "carbs_per_100g": 23,
            "fat_per_100g": 0.3,
            "category": "Fruits"
        },
        {
            "name": "Almonds",
            "brand": "Generic",
            "calories_per_100g": 579,
            "protein_per_100g": 21,
            "carbs_per_100g": 22,
            "fat_per_100g": 50,
            "category": "Nuts"
        }
    ]
    
    for food_data in sample_foods:
        food = Food(**food_data)
        existing = await foods_collection.find_one({"name": food.name})
        if not existing:
            await foods_collection.insert_one(food.dict())
            print(f"Added food: {food.name}")

async def seed_sample_users():
    """Add sample users for testing."""
    sample_users = [
        {
            "email": "admin@fitness.com",
            "password": "admin123",
            "first_name": "System",
            "last_name": "Admin",
            "role": "admin"
        },
        {
            "email": "trainer@fitness.com", 
            "password": "trainer123",
            "first_name": "Ahmed",
            "last_name": "Hassan",
            "role": "trainer"
        },
        {
            "email": "client@fitness.com",
            "password": "client123", 
            "first_name": "Sarah",
            "last_name": "Mohamed",
            "role": "client"
        }
    ]
    
    for user_data in sample_users:
        existing = await users_collection.find_one({"email": user_data["email"]})
        if not existing:
            user = User(
                email=user_data["email"],
                password_hash=get_password_hash(user_data["password"]),
                first_name=user_data["first_name"],
                last_name=user_data["last_name"],
                role=user_data["role"]
            )
            await users_collection.insert_one(user.dict())
            print(f"Added user: {user.email}")

async def main():
    """Run all seed functions."""
    print("Starting database seeding...")
    
    await seed_sample_users()
    await seed_exercises()
    await seed_foods()
    
    print("Database seeding completed!")

if __name__ == "__main__":
    asyncio.run(main())