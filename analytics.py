from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional, Dict, Any
from datetime import date, datetime, timedelta
import statistics

from models import *
from auth import get_current_user, require_client, require_trainer, require_admin
from database import *
from utils import calculate_bmi, get_bmi_category

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/dashboard/client")
async def get_client_dashboard(current_user: dict = Depends(require_client)):
    """Get client dashboard analytics."""
    client_id = current_user["user_id"]
    
    # Get recent data
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    # Body measurements
    measurements = await body_measurements_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date}
    }).sort("date", 1).to_list(100)
    
    # Workout sessions
    workouts = await workout_sessions_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date},
        "completed": True
    }).to_list(100)
    
    # Nutrition logs
    nutrition = await nutrition_logs_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date}
    }).to_list(100)
    
    # Progress entries
    progress = await progress_entries_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date}
    }).sort("date", 1).to_list(100)
    
    # Upcoming appointments
    upcoming_appointments = await appointments_collection.find({
        "client_id": client_id,
        "date": {"$gte": end_date},
        "status": "scheduled"
    }).sort("date", 1).limit(5).to_list(5)
    
    # Calculate metrics
    dashboard_data = {
        "period": f"{start_date} to {end_date}",
        "body_composition": _analyze_body_composition(measurements),
        "workout_summary": _analyze_workouts(workouts),
        "nutrition_summary": _analyze_nutrition(nutrition),
        "progress_trends": _analyze_progress_trends(progress),
        "upcoming_appointments": len(upcoming_appointments),
        "goals_progress": await _analyze_goals_progress(client_id),
        "weekly_schedule": await _get_weekly_schedule(client_id)
    }
    
    return dashboard_data

@router.get("/dashboard/trainer")
async def get_trainer_dashboard(current_user: dict = Depends(require_trainer)):
    """Get trainer dashboard analytics."""
    trainer_id = current_user["user_id"]
    
    # Get trainer's clients
    programs = await workout_programs_collection.find({
        "trainer_id": trainer_id,
        "client_id": {"$ne": None}
    }).to_list(1000)
    
    client_ids = list(set(p["client_id"] for p in programs))
    total_clients = len(client_ids)
    
    # Appointments analytics
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    appointments = await appointments_collection.find({
        "trainer_id": trainer_id,
        "date": {"$gte": start_date}
    }).to_list(1000)
    
    # Revenue analytics
    completed_appointments = [a for a in appointments if a["status"] == "completed"]
    total_revenue = sum(a.get("price", 0) for a in completed_appointments)
    
    # Client progress overview
    client_progress = []
    for client_id in client_ids[:10]:  # Top 10 clients
        latest_progress = await progress_entries_collection.find_one(
            {"client_id": client_id},
            sort=[("date", -1)]
        )
        if latest_progress:
            client_progress.append({
                "client_id": client_id,
                "last_update": latest_progress["date"],
                "weight": latest_progress.get("weight"),
                "energy_level": latest_progress.get("energy_level"),
                "mood": latest_progress.get("mood")
            })
    
    dashboard_data = {
        "period": f"{start_date} to {end_date}",
        "total_clients": total_clients,
        "active_programs": len(programs),
        "appointments": {
            "total": len(appointments),
            "completed": len(completed_appointments),
            "cancelled": len([a for a in appointments if a["status"] == "cancelled"]),
            "upcoming": len([a for a in appointments if a["date"] >= end_date and a["status"] == "scheduled"])
        },
        "revenue": {
            "total": total_revenue,
            "average_per_session": total_revenue / len(completed_appointments) if completed_appointments else 0
        },
        "client_progress_overview": client_progress,
        "recent_activity": await _get_trainer_recent_activity(trainer_id)
    }
    
    return dashboard_data

@router.get("/progress-report/{client_id}")
async def get_progress_report(
    client_id: str,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get detailed progress report for client."""
    
    # Check permissions
    if (current_user["role"] == "client" and current_user["user_id"] != client_id):
        raise HTTPException(status_code=403, detail="Access denied")
    
    if not start_date:
        start_date = date.today() - timedelta(days=90)
    if not end_date:
        end_date = date.today()
    
    # Gather comprehensive data
    measurements = await body_measurements_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date}
    }).sort("date", 1).to_list(1000)
    
    workouts = await workout_sessions_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date}
    }).sort("date", 1).to_list(1000)
    
    nutrition = await nutrition_logs_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date}
    }).sort("date", 1).to_list(1000)
    
    progress_entries = await progress_entries_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date}
    }).sort("date", 1).to_list(1000)
    
    goals = await fitness_goals_collection.find({
        "client_id": client_id
    }).to_list(100)
    
    # Generate comprehensive report
    report = {
        "client_id": client_id,
        "report_period": f"{start_date} to {end_date}",
        "generated_at": datetime.utcnow(),
        "body_composition_analysis": _detailed_body_analysis(measurements),
        "workout_analysis": _detailed_workout_analysis(workouts),
        "nutrition_analysis": _detailed_nutrition_analysis(nutrition),
        "progress_timeline": _create_progress_timeline(progress_entries),
        "goals_assessment": _assess_goals_progress(goals, measurements, workouts),
        "recommendations": _generate_recommendations(measurements, workouts, nutrition, goals),
        "achievements": _identify_achievements(measurements, workouts, nutrition),
        "summary_metrics": _calculate_summary_metrics(measurements, workouts, nutrition)
    }
    
    return report

@router.get("/comparison/{client_id}")
async def get_client_comparison(
    client_id: str,
    comparison_period: int = 30,  # days
    current_user: dict = Depends(get_current_user)
):
    """Compare client's current period with previous period."""
    
    # Check permissions
    if (current_user["role"] == "client" and current_user["user_id"] != client_id):
        raise HTTPException(status_code=403, detail="Access denied")
    
    end_date = date.today()
    current_start = end_date - timedelta(days=comparison_period)
    previous_end = current_start - timedelta(days=1)
    previous_start = previous_end - timedelta(days=comparison_period)
    
    # Get data for both periods
    current_data = await _get_period_data(client_id, current_start, end_date)
    previous_data = await _get_period_data(client_id, previous_start, previous_end)
    
    # Calculate comparisons
    comparison = {
        "comparison_period": f"{comparison_period} days",
        "current_period": f"{current_start} to {end_date}",
        "previous_period": f"{previous_start} to {previous_end}",
        "weight_change": _compare_metric(current_data["avg_weight"], previous_data["avg_weight"]),
        "workout_frequency": _compare_metric(current_data["workout_count"], previous_data["workout_count"]),
        "nutrition_consistency": _compare_metric(current_data["nutrition_logs"], previous_data["nutrition_logs"]),
        "energy_levels": _compare_metric(current_data["avg_energy"], previous_data["avg_energy"]),
        "mood_levels": _compare_metric(current_data["avg_mood"], previous_data["avg_mood"]),
        "improvements": [],
        "areas_for_focus": []
    }
    
    # Identify improvements and focus areas
    if comparison["weight_change"]["change"] < 0:
        comparison["improvements"].append("Weight reduction")
    if comparison["workout_frequency"]["change"] > 0:
        comparison["improvements"].append("Increased workout frequency")
    if comparison["energy_levels"]["change"] > 0:
        comparison["improvements"].append("Improved energy levels")
    
    return comparison

@router.get("/insights/{client_id}")
async def get_ai_insights(
    client_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get AI-powered insights and predictions."""
    
    # Check permissions
    if (current_user["role"] == "client" and current_user["user_id"] != client_id):
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get comprehensive data
    measurements = await body_measurements_collection.find({
        "client_id": client_id,
        "date": {"$gte": date.today() - timedelta(days=180)}
    }).sort("date", 1).to_list(1000)
    
    workouts = await workout_sessions_collection.find({
        "client_id": client_id,
        "date": {"$gte": date.today() - timedelta(days=90)}
    }).sort("date", 1).to_list(1000)
    
    # Generate AI insights
    insights = {
        "predictive_analysis": _predict_progress(measurements, workouts),
        "pattern_recognition": _identify_patterns(measurements, workouts),
        "optimization_suggestions": _suggest_optimizations(measurements, workouts),
        "risk_assessment": _assess_risks(measurements, workouts),
        "motivation_insights": _analyze_motivation_patterns(workouts),
        "plateau_detection": _detect_plateaus(measurements),
        "success_probability": _calculate_success_probability(measurements, workouts)
    }
    
    return insights

# Helper functions for analytics
def _analyze_body_composition(measurements):
    """Analyze body composition trends."""
    if not measurements:
        return {"message": "No body measurements available"}
    
    latest = measurements[-1]
    first = measurements[0]
    
    changes = {}
    if latest.get("weight") and first.get("weight"):
        changes["weight"] = latest["weight"] - first["weight"]
    if latest.get("body_fat_percentage") and first.get("body_fat_percentage"):
        changes["body_fat"] = latest["body_fat_percentage"] - first["body_fat_percentage"]
    
    return {
        "latest_measurements": latest,
        "changes_from_start": changes,
        "measurement_count": len(measurements),
        "tracking_consistency": "excellent" if len(measurements) >= 8 else "good" if len(measurements) >= 4 else "needs_improvement"
    }

def _analyze_workouts(workouts):
    """Analyze workout patterns."""
    if not workouts:
        return {"message": "No workout data available"}
    
    total_duration = sum(w.get("duration_minutes", 0) for w in workouts)
    total_calories = sum(w.get("calories_burned", 0) for w in workouts if w.get("calories_burned"))
    avg_rating = statistics.mean([w["rating"] for w in workouts if w.get("rating")]) if any(w.get("rating") for w in workouts) else None
    
    return {
        "total_workouts": len(workouts),
        "total_duration_hours": round(total_duration / 60, 2),
        "total_calories_burned": total_calories,
        "average_rating": round(avg_rating, 2) if avg_rating else None,
        "consistency": "excellent" if len(workouts) >= 20 else "good" if len(workouts) >= 10 else "needs_improvement"
    }

def _analyze_nutrition(nutrition_logs):
    """Analyze nutrition patterns."""
    if not nutrition_logs:
        return {"message": "No nutrition data available"}
    
    avg_calories = statistics.mean([n["total_calories"] for n in nutrition_logs if n.get("total_calories")])
    avg_protein = statistics.mean([n["total_protein"] for n in nutrition_logs if n.get("total_protein")])
    
    return {
        "logging_days": len(nutrition_logs),
        "average_daily_calories": round(avg_calories, 0),
        "average_daily_protein": round(avg_protein, 1),
        "consistency": "excellent" if len(nutrition_logs) >= 25 else "good" if len(nutrition_logs) >= 15 else "needs_improvement"
    }

def _analyze_progress_trends(progress_entries):
    """Analyze overall progress trends."""
    if not progress_entries:
        return {"message": "No progress data available"}
    
    latest = progress_entries[-1]
    trends = {}
    
    if len(progress_entries) >= 2:
        first = progress_entries[0]
        if latest.get("energy_level") and first.get("energy_level"):
            trends["energy"] = "improving" if latest["energy_level"] > first["energy_level"] else "stable"
        if latest.get("mood") and first.get("mood"):
            trends["mood"] = "improving" if latest["mood"] > first["mood"] else "stable"
    
    return {
        "latest_entry": latest,
        "trends": trends,
        "tracking_frequency": len(progress_entries)
    }

async def _analyze_goals_progress(client_id):
    """Analyze progress toward fitness goals."""
    goals = await fitness_goals_collection.find({"client_id": client_id}).to_list(100)
    
    if not goals:
        return {"message": "No fitness goals set"}
    
    active_goals = [g for g in goals if not g["is_achieved"]]
    achieved_goals = [g for g in goals if g["is_achieved"]]
    
    return {
        "total_goals": len(goals),
        "active_goals": len(active_goals),
        "achieved_goals": len(achieved_goals),
        "completion_rate": round((len(achieved_goals) / len(goals)) * 100, 1) if goals else 0
    }

async def _get_weekly_schedule(client_id):
    """Get upcoming weekly schedule."""
    start_date = date.today()
    end_date = start_date + timedelta(days=7)
    
    appointments = await appointments_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date},
        "status": "scheduled"
    }).sort("date", 1).to_list(20)
    
    return {
        "upcoming_appointments": len(appointments),
        "next_appointment": appointments[0]["date"] if appointments else None
    }

async def _get_trainer_recent_activity(trainer_id):
    """Get trainer's recent activity."""
    recent_programs = await workout_programs_collection.find({
        "trainer_id": trainer_id,
        "created_at": {"$gte": datetime.utcnow() - timedelta(days=7)}
    }).sort("created_at", -1).limit(5).to_list(5)
    
    recent_appointments = await appointments_collection.find({
        "trainer_id": trainer_id,
        "date": {"$gte": date.today() - timedelta(days=7)}
    }).sort("date", -1).limit(5).to_list(5)
    
    return {
        "recent_programs_created": len(recent_programs),
        "recent_appointments": len(recent_appointments)
    }

def _compare_metric(current, previous):
    """Compare two metrics and return change analysis."""
    if current is None or previous is None:
        return {"current": current, "previous": previous, "change": None, "percentage_change": None}
    
    change = current - previous
    percentage_change = (change / previous) * 100 if previous != 0 else 0
    
    return {
        "current": current,
        "previous": previous,
        "change": round(change, 2),
        "percentage_change": round(percentage_change, 2),
        "trend": "improving" if change > 0 else "declining" if change < 0 else "stable"
    }

async def _get_period_data(client_id, start_date, end_date):
    """Get aggregated data for a specific period."""
    measurements = await body_measurements_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date}
    }).to_list(1000)
    
    workouts = await workout_sessions_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date},
        "completed": True
    }).to_list(1000)
    
    nutrition = await nutrition_logs_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date}
    }).to_list(1000)
    
    progress = await progress_entries_collection.find({
        "client_id": client_id,
        "date": {"$gte": start_date, "$lte": end_date}
    }).to_list(1000)
    
    weights = [m["weight"] for m in measurements if m.get("weight")]
    energy_levels = [p["energy_level"] for p in progress if p.get("energy_level")]
    mood_levels = [p["mood"] for p in progress if p.get("mood")]
    
    return {
        "avg_weight": statistics.mean(weights) if weights else None,
        "workout_count": len(workouts),
        "nutrition_logs": len(nutrition),
        "avg_energy": statistics.mean(energy_levels) if energy_levels else None,
        "avg_mood": statistics.mean(mood_levels) if mood_levels else None
    }

# Placeholder functions for advanced AI features
def _predict_progress(measurements, workouts):
    return {"message": "Progress prediction coming soon"}

def _identify_patterns(measurements, workouts):
    return {"message": "Pattern recognition coming soon"}

def _suggest_optimizations(measurements, workouts):
    return {"message": "Optimization suggestions coming soon"}

def _assess_risks(measurements, workouts):
    return {"message": "Risk assessment coming soon"}

def _analyze_motivation_patterns(workouts):
    return {"message": "Motivation analysis coming soon"}

def _detect_plateaus(measurements):
    return {"message": "Plateau detection coming soon"}

def _calculate_success_probability(measurements, workouts):
    return {"message": "Success probability calculation coming soon"}

def _detailed_body_analysis(measurements):
    return {"message": "Detailed body analysis coming soon"}

def _detailed_workout_analysis(workouts):
    return {"message": "Detailed workout analysis coming soon"}

def _detailed_nutrition_analysis(nutrition):
    return {"message": "Detailed nutrition analysis coming soon"}

def _create_progress_timeline(progress_entries):
    return {"message": "Progress timeline coming soon"}

def _assess_goals_progress(goals, measurements, workouts):
    return {"message": "Goals assessment coming soon"}

def _generate_recommendations(measurements, workouts, nutrition, goals):
    return {"message": "Recommendations generation coming soon"}

def _identify_achievements(measurements, workouts, nutrition):
    return {"message": "Achievements identification coming soon"}

def _calculate_summary_metrics(measurements, workouts, nutrition):
    return {"message": "Summary metrics calculation coming soon"}