from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime, timedelta

from models import *
from auth import get_current_user, require_admin
from database import notifications_collection

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.post("/", response_model=Notification)
async def create_notification(
    notification_data: NotificationCreate,
    current_user: dict = Depends(require_admin)
):
    """Create notification (admin only)."""
    notification = Notification(**notification_data.dict())
    await notifications_collection.insert_one(notification.dict())
    return notification

@router.get("/", response_model=List[Notification])
async def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    current_user: dict = Depends(get_current_user)
):
    """Get notifications for current user."""
    query = {"user_id": current_user["user_id"]}
    
    if unread_only:
        query["is_read"] = False
    
    notifications = await notifications_collection.find(query).sort("created_at", -1).limit(limit).to_list(limit)
    return [Notification(**n) for n in notifications]

@router.patch("/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Mark notification as read."""
    result = await notifications_collection.update_one(
        {"id": notification_id, "user_id": current_user["user_id"]},
        {"$set": {"is_read": True}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    return {"message": "Notification marked as read"}

@router.patch("/mark-all-read")
async def mark_all_notifications_read(current_user: dict = Depends(get_current_user)):
    """Mark all notifications as read for current user."""
    result = await notifications_collection.update_many(
        {"user_id": current_user["user_id"], "is_read": False},
        {"$set": {"is_read": True}}
    )
    
    return {"message": f"Marked {result.modified_count} notifications as read"}

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete notification."""
    result = await notifications_collection.delete_one(
        {"id": notification_id, "user_id": current_user["user_id"]}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    return {"message": "Notification deleted"}

@router.get("/count")
async def get_notification_count(current_user: dict = Depends(get_current_user)):
    """Get notification counts."""
    total_count = await notifications_collection.count_documents({"user_id": current_user["user_id"]})
    unread_count = await notifications_collection.count_documents({
        "user_id": current_user["user_id"],
        "is_read": False
    })
    
    return {
        "total_notifications": total_count,
        "unread_notifications": unread_count
    }

# Automated notification functions
async def create_workout_reminder(client_id: str, workout_date: datetime):
    """Create workout reminder notification."""
    notification = Notification(
        user_id=client_id,
        title="Workout Reminder",
        message=f"Don't forget your workout scheduled for {workout_date.strftime('%Y-%m-%d %H:%M')}",
        type="workout_reminder",
        scheduled_for=workout_date - timedelta(hours=1)  # Remind 1 hour before
    )
    await notifications_collection.insert_one(notification.dict())

async def create_appointment_reminder(client_id: str, trainer_name: str, appointment_date: datetime):
    """Create appointment reminder notification."""
    notification = Notification(
        user_id=client_id,
        title="Appointment Reminder",
        message=f"You have an appointment with {trainer_name} tomorrow at {appointment_date.strftime('%H:%M')}",
        type="appointment_reminder",
        scheduled_for=appointment_date - timedelta(hours=24)  # Remind 24 hours before
    )
    await notifications_collection.insert_one(notification.dict())

async def create_progress_celebration(client_id: str, achievement: str):
    """Create progress celebration notification."""
    notification = Notification(
        user_id=client_id,
        title="Achievement Unlocked! 🎉",
        message=f"Congratulations! You've {achievement}",
        type="achievement"
    )
    await notifications_collection.insert_one(notification.dict())

async def create_goal_milestone(client_id: str, goal_name: str, progress_percentage: float):
    """Create goal milestone notification."""
    notification = Notification(
        user_id=client_id,
        title="Goal Progress Update",
        message=f"Great job! You're {progress_percentage:.1f}% of the way to achieving your goal: {goal_name}",
        type="goal_progress"
    )
    await notifications_collection.insert_one(notification.dict())

async def create_nutrition_reminder(client_id: str):
    """Create nutrition logging reminder."""
    notification = Notification(
        user_id=client_id,
        title="Nutrition Tracking Reminder",
        message="Don't forget to log your meals today to stay on track with your nutrition goals!",
        type="nutrition_reminder"
    )
    await notifications_collection.insert_one(notification.dict())