from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import date, datetime, timedelta

from models import *
from auth import get_current_user, require_client, require_trainer
from database import (
    workout_programs_collection, 
    workout_sessions_collection, 
    exercises_collection,
    progress_entries_collection
)

router = APIRouter(prefix="/workouts", tags=["workouts"])

# Workout session endpoints
@router.post("/sessions", response_model=WorkoutSession)
async def create_workout_session(
    session_data: WorkoutSessionCreate,
    current_user: dict = Depends(require_client)
):
    """Create workout session."""
    session = WorkoutSession(
        client_id=current_user["user_id"],
        **session_data.dict()
    )
    
    await workout_sessions_collection.insert_one(session.dict())
    return session

@router.get("/sessions", response_model=List[WorkoutSession])
async def get_workout_sessions(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    program_id: Optional[str] = None,
    limit: int = 50,
    current_user: dict = Depends(require_client)
):
    """Get workout sessions for client."""
    query = {"client_id": current_user["user_id"]}
    
    if program_id:
        query["program_id"] = program_id
    
    if start_date or end_date:
        date_query = {}
        if start_date:
            date_query["$gte"] = start_date
        if end_date:
            date_query["$lte"] = end_date
        query["date"] = date_query
    
    sessions = await workout_sessions_collection.find(query).sort("date", -1).limit(limit).to_list(limit)
    return [WorkoutSession(**s) for s in sessions]

@router.get("/sessions/{session_id}", response_model=WorkoutSession)
async def get_workout_session(
    session_id: str,
    current_user: dict = Depends(require_client)
):
    """Get specific workout session."""
    session = await workout_sessions_collection.find_one({
        "id": session_id,
        "client_id": current_user["user_id"]
    })
    if not session:
        raise HTTPException(status_code=404, detail="Workout session not found")
    return WorkoutSession(**session)

@router.put("/sessions/{session_id}", response_model=WorkoutSession)
async def update_workout_session(
    session_id: str,
    session_update: WorkoutSessionCreate,
    current_user: dict = Depends(require_client)
):
    """Update workout session."""
    update_data = session_update.dict(exclude_unset=True)
    
    result = await workout_sessions_collection.update_one(
        {"id": session_id, "client_id": current_user["user_id"]},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Workout session not found")
    
    updated_session = await workout_sessions_collection.find_one({
        "id": session_id,
        "client_id": current_user["user_id"]
    })
    return WorkoutSession(**updated_session)

@router.delete("/sessions/{session_id}")
async def delete_workout_session(
    session_id: str,
    current_user: dict = Depends(require_client)
):
    """Delete workout session."""
    result = await workout_sessions_collection.delete_one({
        "id": session_id,
        "client_id": current_user["user_id"]
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Workout session not found")
    
    return {"message": "Workout session deleted successfully"}

# Progress tracking endpoints
@router.post("/progress", response_model=ProgressEntry)
async def create_progress_entry(
    progress_data: ProgressEntryCreate,
    current_user: dict = Depends(require_client)
):
    """Create progress entry."""
    progress = ProgressEntry(
        client_id=current_user["user_id"],
        **progress_data.dict()
    )
    
    await progress_entries_collection.insert_one(progress.dict())
    return progress

@router.get("/progress", response_model=List[ProgressEntry])
async def get_progress_entries(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = 50,
    current_user: dict = Depends(require_client)
):
    """Get progress entries for client."""
    query = {"client_id": current_user["user_id"]}
    
    if start_date or end_date:
        date_query = {}
        if start_date:
            date_query["$gte"] = start_date
        if end_date:
            date_query["$lte"] = end_date
        query["date"] = date_query
    
    entries = await progress_entries_collection.find(query).sort("date", -1).limit(limit).to_list(limit)
    return [ProgressEntry(**e) for e in entries]

# Workout analytics endpoints
@router.get("/analytics/summary")
async def get_workout_summary(
    days: int = 30,
    current_user: dict = Depends(require_client)
):
    """Get workout summary for specified days."""
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    sessions = await workout_sessions_collection.find({
        "client_id": current_user["user_id"],
        "date": {"$gte": start_date, "$lte": end_date},
        "completed": True
    }).to_list(1000)
    
    if not sessions:
        return {"message": f"No completed workouts in the last {days} days"}
    
    total_sessions = len(sessions)
    total_duration = sum(s.get("duration_minutes", 0) for s in sessions)
    total_calories = sum(s.get("calories_burned", 0) for s in sessions if s.get("calories_burned"))
    avg_rating = sum(s.get("rating", 0) for s in sessions if s.get("rating")) / len([s for s in sessions if s.get("rating")])
    
    # Workout frequency by day of week
    day_counts = {}
    for session in sessions:
        day_name = session["date"].strftime("%A")
        day_counts[day_name] = day_counts.get(day_name, 0) + 1
    
    return {
        "period": f"Last {days} days",
        "total_workouts": total_sessions,
        "total_duration_minutes": total_duration,
        "total_duration_hours": round(total_duration / 60, 2),
        "total_calories_burned": total_calories,
        "average_rating": round(avg_rating, 2) if avg_rating else None,
        "workouts_per_week": round((total_sessions / days) * 7, 2),
        "workout_frequency_by_day": day_counts,
        "consistency_percentage": round((total_sessions / days) * 100, 2)
    }

@router.get("/analytics/strength-progress")
async def get_strength_progress(
    exercise_name: Optional[str] = None,
    current_user: dict = Depends(require_client)
):
    """Get strength progress for specific exercise or all exercises."""
    sessions = await workout_sessions_collection.find({
        "client_id": current_user["user_id"],
        "completed": True
    }).sort("date", 1).to_list(1000)
    
    strength_progress = {}
    
    for session in sessions:
        for exercise in session.get("exercises_completed", []):
            ex_name = exercise.get("name")
            if exercise_name and ex_name != exercise_name:
                continue
            
            if ex_name not in strength_progress:
                strength_progress[ex_name] = []
            
            # Track max weight and total volume
            sets = exercise.get("sets", [])
            if sets:
                max_weight = max(s.get("weight", 0) for s in sets if s.get("weight"))
                total_volume = sum(s.get("weight", 0) * s.get("reps", 0) for s in sets)
                
                strength_progress[ex_name].append({
                    "date": session["date"],
                    "max_weight": max_weight,
                    "total_volume": total_volume,
                    "sets_count": len(sets)
                })
    
    return {
        "strength_progress": strength_progress,
        "exercise_filter": exercise_name
    }

# Workout recommendations endpoint
@router.get("/recommendations")
async def get_workout_recommendations(current_user: dict = Depends(require_client)):
    """Get personalized workout recommendations."""
    # Get recent workout history
    recent_sessions = await workout_sessions_collection.find({
        "client_id": current_user["user_id"],
        "date": {"$gte": date.today() - timedelta(days=14)}
    }).to_list(100)
    
    # Analyze workout patterns
    exercise_frequency = {}
    muscle_groups_worked = {}
    
    for session in recent_sessions:
        for exercise in session.get("exercises_completed", []):
            ex_name = exercise.get("name")
            if ex_name:
                exercise_frequency[ex_name] = exercise_frequency.get(ex_name, 0) + 1
            
            # Count muscle groups (if available in exercise data)
            muscle_groups = exercise.get("muscle_groups", [])
            for muscle in muscle_groups:
                muscle_groups_worked[muscle] = muscle_groups_worked.get(muscle, 0) + 1
    
    # Get all available exercises
    all_exercises = await exercises_collection.find().to_list(200)
    
    # Find underworked muscle groups
    all_muscle_groups = set()
    for ex in all_exercises:
        all_muscle_groups.update(ex.get("muscle_groups", []))
    
    underworked_muscles = []
    for muscle in all_muscle_groups:
        if muscle_groups_worked.get(muscle, 0) < 2:  # Less than twice in 2 weeks
            underworked_muscles.append(muscle)
    
    # Recommend exercises for underworked muscles
    recommended_exercises = []
    for exercise in all_exercises:
        exercise_muscles = set(exercise.get("muscle_groups", []))
        if exercise_muscles.intersection(underworked_muscles):
            recommended_exercises.append({
                "name": exercise["name"],
                "type": exercise["exercise_type"],
                "muscle_groups": exercise["muscle_groups"],
                "difficulty": exercise.get("difficulty_level", 1),
                "reason": f"Targets underworked muscle groups: {', '.join(exercise_muscles.intersection(underworked_muscles))}"
            })
    
    return {
        "recent_workout_analysis": {
            "total_sessions": len(recent_sessions),
            "most_frequent_exercises": sorted(exercise_frequency.items(), key=lambda x: x[1], reverse=True)[:5],
            "muscle_groups_frequency": muscle_groups_worked
        },
        "underworked_muscle_groups": underworked_muscles,
        "recommended_exercises": recommended_exercises[:10],  # Top 10 recommendations
        "general_tips": [
            "Try to work each muscle group at least 2-3 times per week",
            "Include both compound and isolation exercises",
            "Progressive overload is key for strength gains",
            "Allow adequate rest between intense sessions"
        ]
    }