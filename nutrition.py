from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import date, datetime

from models import *
from auth import get_current_user, require_client, require_trainer
from database import foods_collection, meal_plans_collection, nutrition_logs_collection

router = APIRouter(prefix="/nutrition", tags=["nutrition"])

# Food endpoints
@router.post("/foods", response_model=Food)
async def create_food(
    food_data: FoodCreate,
    current_user: dict = Depends(require_trainer)
):
    """Create food item (trainers only)."""
    food = Food(**food_data.dict())
    await foods_collection.insert_one(food.dict())
    return food

@router.get("/foods", response_model=List[Food])
async def search_foods(
    search: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 50
):
    """Search foods by name or category."""
    query = {}
    
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"brand": {"$regex": search, "$options": "i"}}
        ]
    
    if category:
        query["category"] = category
    
    foods = await foods_collection.find(query).limit(limit).to_list(limit)
    return [Food(**f) for f in foods]

@router.get("/foods/{food_id}", response_model=Food)
async def get_food(food_id: str):
    """Get specific food item."""
    food = await foods_collection.find_one({"id": food_id})
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    return Food(**food)

# Meal plan endpoints
@router.post("/meal-plans", response_model=MealPlan)
async def create_meal_plan(
    meal_plan_data: MealPlanCreate,
    current_user: dict = Depends(require_trainer)
):
    """Create meal plan (trainers only)."""
    meal_plan = MealPlan(
        trainer_id=current_user["user_id"],
        **meal_plan_data.dict()
    )
    
    await meal_plans_collection.insert_one(meal_plan.dict())
    return meal_plan

@router.get("/meal-plans", response_model=List[MealPlan])
async def get_meal_plans(current_user: dict = Depends(get_current_user)):
    """Get meal plans."""
    if current_user["role"] == "trainer":
        # Trainers see their created meal plans
        meal_plans = await meal_plans_collection.find(
            {"trainer_id": current_user["user_id"]}
        ).to_list(100)
    else:
        # Clients see their assigned meal plans
        meal_plans = await meal_plans_collection.find(
            {"client_id": current_user["user_id"]}
        ).to_list(100)
    
    return [MealPlan(**mp) for mp in meal_plans]

@router.get("/meal-plans/{plan_id}", response_model=MealPlan)
async def get_meal_plan(
    plan_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get specific meal plan."""
    meal_plan = await meal_plans_collection.find_one({"id": plan_id})
    if not meal_plan:
        raise HTTPException(status_code=404, detail="Meal plan not found")
    
    # Check access permissions
    if (current_user["role"] == "client" and 
        meal_plan["client_id"] != current_user["user_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return MealPlan(**meal_plan)

# Nutrition log endpoints
@router.post("/logs", response_model=NutritionLog)
async def create_nutrition_log(
    log_data: NutritionLogCreate,
    current_user: dict = Depends(require_client)
):
    """Create nutrition log entry."""
    # Calculate totals from meals
    total_calories = 0
    total_protein = total_carbs = total_fat = 0
    
    for meal in log_data.meals:
        for food_item in meal.get("foods", []):
            food = await foods_collection.find_one({"id": food_item["food_id"]})
            if food:
                quantity_multiplier = food_item["quantity"] / 100  # Convert to per 100g
                total_calories += food["calories_per_100g"] * quantity_multiplier
                total_protein += food["protein_per_100g"] * quantity_multiplier
                total_carbs += food["carbs_per_100g"] * quantity_multiplier
                total_fat += food["fat_per_100g"] * quantity_multiplier
    
    nutrition_log = NutritionLog(
        client_id=current_user["user_id"],
        total_calories=round(total_calories, 2),
        total_protein=round(total_protein, 2),
        total_carbs=round(total_carbs, 2),
        total_fat=round(total_fat, 2),
        **log_data.dict()
    )
    
    await nutrition_logs_collection.insert_one(nutrition_log.dict())
    return nutrition_log

@router.get("/logs", response_model=List[NutritionLog])
async def get_nutrition_logs(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = 30,
    current_user: dict = Depends(require_client)
):
    """Get nutrition logs for client."""
    query = {"client_id": current_user["user_id"]}
    
    if start_date or end_date:
        date_query = {}
        if start_date:
            date_query["$gte"] = start_date
        if end_date:
            date_query["$lte"] = end_date
        query["date"] = date_query
    
    logs = await nutrition_logs_collection.find(query).sort("date", -1).limit(limit).to_list(limit)
    return [NutritionLog(**log) for log in logs]

@router.get("/analytics/weekly")
async def get_weekly_nutrition_analytics(
    current_user: dict = Depends(require_client)
):
    """Get weekly nutrition analytics."""
    # Get last 7 days of logs
    end_date = date.today()
    start_date = end_date - timedelta(days=7)
    
    logs = await nutrition_logs_collection.find({
        "client_id": current_user["user_id"],
        "date": {"$gte": start_date, "$lte": end_date}
    }).to_list(100)
    
    total_days = len(logs)
    if total_days == 0:
        return {"message": "No nutrition data for the past week"}
    
    # Calculate averages
    avg_calories = sum(log.get("total_calories", 0) for log in logs) / total_days
    avg_protein = sum(log.get("total_protein", 0) for log in logs) / total_days
    avg_carbs = sum(log.get("total_carbs", 0) for log in logs) / total_days
    avg_fat = sum(log.get("total_fat", 0) for log in logs) / total_days
    avg_water = sum(log.get("water_intake", 0) for log in logs) / total_days
    
    return {
        "period": f"{start_date} to {end_date}",
        "days_logged": total_days,
        "averages": {
            "calories": round(avg_calories, 2),
            "protein": round(avg_protein, 2),
            "carbs": round(avg_carbs, 2),
            "fat": round(avg_fat, 2),
            "water_intake": round(avg_water, 2)
        },
        "daily_breakdown": [
            {
                "date": log["date"],
                "calories": log.get("total_calories", 0),
                "protein": log.get("total_protein", 0),
                "carbs": log.get("total_carbs", 0),
                "fat": log.get("total_fat", 0),
                "water": log.get("water_intake", 0)
            }
            for log in logs
        ]
    }