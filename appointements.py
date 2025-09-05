from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import date, datetime, time

from models import *
from auth import get_current_user, require_client, require_trainer
from database import appointments_collection, users_collection, trainer_profiles_collection

router = APIRouter(prefix="/appointments", tags=["appointments"])

@router.post("/", response_model=Appointment)
async def create_appointment(
    appointment_data: AppointmentCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create appointment (both trainers and clients can create)."""
    # Verify trainer and client exist
    trainer = await users_collection.find_one({"id": appointment_data.trainer_id, "role": "trainer"})
    client = await users_collection.find_one({"id": appointment_data.client_id, "role": "client"})
    
    if not trainer:
        raise HTTPException(status_code=404, detail="Trainer not found")
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Check if user has permission to create this appointment
    if (current_user["role"] == "trainer" and current_user["user_id"] != appointment_data.trainer_id):
        raise HTTPException(status_code=403, detail="Can only create appointments for yourself")
    if (current_user["role"] == "client" and current_user["user_id"] != appointment_data.client_id):
        raise HTTPException(status_code=403, detail="Can only create appointments for yourself")
    
    # Check for time conflicts
    existing_appointment = await appointments_collection.find_one({
        "$or": [
            {"trainer_id": appointment_data.trainer_id},
            {"client_id": appointment_data.client_id}
        ],
        "date": appointment_data.date,
        "status": {"$in": ["scheduled"]},
        "$or": [
            {
                "start_time": {"$lte": appointment_data.start_time},
                "end_time": {"$gt": appointment_data.start_time}
            },
            {
                "start_time": {"$lt": appointment_data.end_time},
                "end_time": {"$gte": appointment_data.end_time}
            }
        ]
    })
    
    if existing_appointment:
        raise HTTPException(status_code=400, detail="Time slot conflicts with existing appointment")
    
    appointment = Appointment(**appointment_data.dict())
    await appointments_collection.insert_one(appointment.dict())
    return appointment

@router.get("/", response_model=List[Appointment])
async def get_appointments(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    status: Optional[AppointmentStatus] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get appointments for current user."""
    # Build query based on user role
    if current_user["role"] == "trainer":
        query = {"trainer_id": current_user["user_id"]}
    elif current_user["role"] == "client":
        query = {"client_id": current_user["user_id"]}
    else:  # admin
        query = {}
    
    # Add date filters
    if start_date or end_date:
        date_query = {}
        if start_date:
            date_query["$gte"] = start_date
        if end_date:
            date_query["$lte"] = end_date
        query["date"] = date_query
    
    if status:
        query["status"] = status
    
    appointments = await appointments_collection.find(query).sort("date", 1).to_list(200)
    return [Appointment(**a) for a in appointments]

@router.get("/{appointment_id}", response_model=Appointment)
async def get_appointment(
    appointment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get specific appointment."""
    appointment = await appointments_collection.find_one({"id": appointment_id})
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check access permissions
    if (current_user["role"] == "trainer" and appointment["trainer_id"] != current_user["user_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    if (current_user["role"] == "client" and appointment["client_id"] != current_user["user_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return Appointment(**appointment)

@router.put("/{appointment_id}", response_model=Appointment)
async def update_appointment(
    appointment_id: str,
    appointment_update: AppointmentCreate,
    current_user: dict = Depends(get_current_user)
):
    """Update appointment."""
    appointment = await appointments_collection.find_one({"id": appointment_id})
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check permissions
    if (current_user["role"] not in ["admin"] and 
        appointment["trainer_id"] != current_user["user_id"] and 
        appointment["client_id"] != current_user["user_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = appointment_update.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    await appointments_collection.update_one(
        {"id": appointment_id},
        {"$set": update_data}
    )
    
    updated_appointment = await appointments_collection.find_one({"id": appointment_id})
    return Appointment(**updated_appointment)

@router.patch("/{appointment_id}/status")
async def update_appointment_status(
    appointment_id: str,
    status: AppointmentStatus,
    notes: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Update appointment status."""
    appointment = await appointments_collection.find_one({"id": appointment_id})
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check permissions
    if (current_user["role"] not in ["admin"] and 
        appointment["trainer_id"] != current_user["user_id"] and 
        appointment["client_id"] != current_user["user_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = {
        "status": status,
        "updated_at": datetime.utcnow()
    }
    
    if notes:
        update_data["notes"] = notes
    
    await appointments_collection.update_one(
        {"id": appointment_id},
        {"$set": update_data}
    )
    
    return {"message": f"Appointment status updated to {status}"}

@router.delete("/{appointment_id}")
async def cancel_appointment(
    appointment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Cancel appointment."""
    appointment = await appointments_collection.find_one({"id": appointment_id})
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check permissions
    if (current_user["role"] not in ["admin"] and 
        appointment["trainer_id"] != current_user["user_id"] and 
        appointment["client_id"] != current_user["user_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Update status to cancelled instead of deleting
    await appointments_collection.update_one(
        {"id": appointment_id},
        {"$set": {"status": "cancelled", "updated_at": datetime.utcnow()}}
    )
    
    return {"message": "Appointment cancelled successfully"}

@router.get("/trainer/{trainer_id}/availability")
async def get_trainer_availability(
    trainer_id: str,
    target_date: date,
    current_user: dict = Depends(get_current_user)
):
    """Get trainer availability for a specific date."""
    # Verify trainer exists
    trainer = await users_collection.find_one({"id": trainer_id, "role": "trainer"})
    if not trainer:
        raise HTTPException(status_code=404, detail="Trainer not found")
    
    # Get trainer's appointments for the date
    appointments = await appointments_collection.find({
        "trainer_id": trainer_id,
        "date": target_date,
        "status": {"$in": ["scheduled"]}
    }).to_list(100)
    
    # Define working hours (can be made configurable per trainer)
    working_start = time(8, 0)  # 8:00 AM
    working_end = time(22, 0)   # 10:00 PM
    slot_duration = 60  # 60 minutes per slot
    
    # Generate all possible time slots
    available_slots = []
    current_time = datetime.combine(target_date, working_start)
    end_time = datetime.combine(target_date, working_end)
    
    while current_time + timedelta(minutes=slot_duration) <= end_time:
        slot_start = current_time.time().strftime("%H:%M")
        slot_end = (current_time + timedelta(minutes=slot_duration)).time().strftime("%H:%M")
        
        # Check if slot conflicts with existing appointments
        is_available = True
        for appointment in appointments:
            if (appointment["start_time"] <= slot_start < appointment["end_time"] or
                appointment["start_time"] < slot_end <= appointment["end_time"]):
                is_available = False
                break
        
        if is_available:
            available_slots.append({
                "start_time": slot_start,
                "end_time": slot_end
            })
        
        current_time += timedelta(minutes=slot_duration)
    
    return {
        "trainer_id": trainer_id,
        "trainer_name": f"{trainer['first_name']} {trainer['last_name']}",
        "date": target_date,
        "available_slots": available_slots,
        "total_available_slots": len(available_slots)
    }

@router.get("/analytics/summary")
async def get_appointment_analytics(
    days: int = 30,
    current_user: dict = Depends(require_trainer)
):
    """Get appointment analytics for trainer."""
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    appointments = await appointments_collection.find({
        "trainer_id": current_user["user_id"],
        "date": {"$gte": start_date, "$lte": end_date}
    }).to_list(1000)
    
    if not appointments:
        return {"message": f"No appointments in the last {days} days"}
    
    # Calculate statistics
    total_appointments = len(appointments)
    completed = len([a for a in appointments if a["status"] == "completed"])
    cancelled = len([a for a in appointments if a["status"] == "cancelled"])
    no_shows = len([a for a in appointments if a["status"] == "no_show"])
    
    total_revenue = sum(a.get("price", 0) for a in appointments if a["status"] == "completed")
    
    # Appointment frequency by day of week
    day_counts = {}
    for appointment in appointments:
        day_name = appointment["date"].strftime("%A")
        day_counts[day_name] = day_counts.get(day_name, 0) + 1
    
    return {
        "period": f"Last {days} days",
        "total_appointments": total_appointments,
        "completed_appointments": completed,
        "cancelled_appointments": cancelled,
        "no_shows": no_shows,
        "completion_rate": round((completed / total_appointments) * 100, 2) if total_appointments > 0 else 0,
        "total_revenue": total_revenue,
        "average_revenue_per_appointment": round(total_revenue / completed, 2) if completed > 0 else 0,
        "appointments_per_day": day_counts,
        "utilization_rate": round((total_appointments / (days * 8)) * 100, 2)  # Assuming 8 slots per day
    }