from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer
from starlette.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime, date, timedelta
import bcrypt

# Import our models and utilities
from models import *
from auth import *
from database import *
from utils import *

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create the main app
app = FastAPI(
    title="AMR Fitness Coach API",
    description="Comprehensive fitness coaching platform API",
    version="1.0.0"
)

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# Authentication endpoints
@api_router.post("/auth/register", response_model=dict)
async def register(user_data: UserCreate):
    """Register a new user."""
    try:
        # Check if user exists
        existing_user = await users_collection.find_one({"email": user_data.email})
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash password
        hashed_password = get_password_hash(user_data.password)
        
        # Create user
        user = User(
            email=user_data.email,
            password_hash=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone=user_data.phone,
            role=user_data.role
        )
        
        await users_collection.insert_one(user.dict())
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.id, "role": user.role}
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "name": f"{user.first_name} {user.last_name}",
                "role": user.role
            }
        }
    
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )

@api_router.post("/auth/login", response_model=dict)
async def login(login_data: UserLogin):
    """Login user."""
    try:
        # Find user
        user = await users_collection.find_one({"email": login_data.email})
        if not user or not verify_password(login_data.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        if not user["is_active"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is deactivated"
            )
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user["id"], "role": user["role"]}
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": f"{user['first_name']} {user['last_name']}",
                "role": user["role"]
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

# User management endpoints
@api_router.get("/users/me", response_model=User)
async def get_current_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile."""
    user = await users_collection.find_one({"id": current_user["user_id"]})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return User(**user)

@api_router.put("/users/me", response_model=User)
async def update_current_user(
    user_update: UserUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update current user profile."""
    update_data = user_update.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    await users_collection.update_one(
        {"id": current_user["user_id"]},
        {"$set": update_data}
    )
    
    updated_user = await users_collection.find_one({"id": current_user["user_id"]})
    return User(**updated_user)

# Client profile endpoints
@api_router.post("/clients/profile", response_model=ClientProfile)
async def create_client_profile(
    profile_data: ClientProfileCreate,
    current_user: dict = Depends(require_client)
):
    """Create client profile."""
    profile = ClientProfile(
        user_id=current_user["user_id"],
        **profile_data.dict()
    )
    
    await client_profiles_collection.insert_one(profile.dict())
    return profile

@api_router.get("/clients/profile", response_model=ClientProfile)
async def get_client_profile(current_user: dict = Depends(require_client)):
    """Get client profile."""
    profile = await client_profiles_collection.find_one({"user_id": current_user["user_id"]})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return ClientProfile(**profile)

@api_router.put("/clients/profile", response_model=ClientProfile)
async def update_client_profile(
    profile_update: ClientProfileCreate,
    current_user: dict = Depends(require_client)
):
    """Update client profile."""
    update_data = profile_update.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    await client_profiles_collection.update_one(
        {"user_id": current_user["user_id"]},
        {"$set": update_data}
    )
    
    updated_profile = await client_profiles_collection.find_one({"user_id": current_user["user_id"]})
    return ClientProfile(**updated_profile)

# Trainer profile endpoints
@api_router.post("/trainers/profile", response_model=TrainerProfile)
async def create_trainer_profile(
    profile_data: TrainerProfileCreate,
    current_user: dict = Depends(require_trainer)
):
    """Create trainer profile."""
    profile = TrainerProfile(
        user_id=current_user["user_id"],
        **profile_data.dict()
    )
    
    await trainer_profiles_collection.insert_one(profile.dict())
    return profile

@api_router.get("/trainers/profile", response_model=TrainerProfile)
async def get_trainer_profile(current_user: dict = Depends(require_trainer)):
    """Get trainer profile."""
    profile = await trainer_profiles_collection.find_one({"user_id": current_user["user_id"]})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return TrainerProfile(**profile)

@api_router.get("/trainers", response_model=List[dict])
async def get_all_trainers():
    """Get all trainers for client selection."""
    trainers = []
    
    # Get all trainer users
    trainer_users = await users_collection.find({"role": "trainer", "is_active": True}).to_list(100)
    
    for user in trainer_users:
        # Get trainer profile
        profile = await trainer_profiles_collection.find_one({"user_id": user["id"]})
        
        trainer_info = {
            "id": user["id"],
            "name": f"{user['first_name']} {user['last_name']}",
            "email": user["email"],
            "profile_picture": user.get("profile_picture"),
            "bio": profile.get("bio") if profile else None,
            "specializations": profile.get("specializations", []) if profile else [],
            "experience_years": profile.get("experience_years") if profile else None,
            "hourly_rate": profile.get("hourly_rate") if profile else None
        }
        trainers.append(trainer_info)
    
    return trainers

# Body measurements endpoints
@api_router.post("/body-measurements", response_model=BodyMeasurement)
async def create_body_measurement(
    measurement_data: BodyMeasurementCreate,
    current_user: dict = Depends(require_client)
):
    """Create body measurement entry."""
    measurement = BodyMeasurement(
        client_id=current_user["user_id"],
        **measurement_data.dict()
    )
    
    await body_measurements_collection.insert_one(measurement.dict())
    return measurement

@api_router.get("/body-measurements", response_model=List[BodyMeasurement])
async def get_body_measurements(
    limit: int = 50,
    current_user: dict = Depends(require_client)
):
    """Get client's body measurements."""
    measurements = await body_measurements_collection.find(
        {"client_id": current_user["user_id"]}
    ).sort("date", -1).limit(limit).to_list(limit)
    
    return [BodyMeasurement(**m) for m in measurements]

# Fitness goals endpoints
@api_router.post("/fitness-goals", response_model=FitnessGoal)
async def create_fitness_goal(
    goal_data: FitnessGoalCreate,
    current_user: dict = Depends(require_client)
):
    """Create fitness goal."""
    goal = FitnessGoal(
        client_id=current_user["user_id"],
        **goal_data.dict()
    )
    
    await fitness_goals_collection.insert_one(goal.dict())
    return goal

@api_router.get("/fitness-goals", response_model=List[FitnessGoal])
async def get_fitness_goals(current_user: dict = Depends(require_client)):
    """Get client's fitness goals."""
    goals = await fitness_goals_collection.find(
        {"client_id": current_user["user_id"]}
    ).sort("created_at", -1).to_list(50)
    
    return [FitnessGoal(**g) for g in goals]

# Exercise endpoints
@api_router.post("/exercises", response_model=Exercise)
async def create_exercise(
    exercise_data: ExerciseCreate,
    current_user: dict = Depends(require_trainer)
):
    """Create exercise (trainers only)."""
    exercise = Exercise(**exercise_data.dict())
    await exercises_collection.insert_one(exercise.dict())
    return exercise

@api_router.get("/exercises", response_model=List[Exercise])
async def get_exercises(
    exercise_type: Optional[ExerciseType] = None,
    muscle_group: Optional[str] = None,
    limit: int = 100
):
    """Get exercises with optional filtering."""
    query = {}
    if exercise_type:
        query["exercise_type"] = exercise_type
    if muscle_group:
        query["muscle_groups"] = {"$in": [muscle_group]}
    
    exercises = await exercises_collection.find(query).limit(limit).to_list(limit)
    return [Exercise(**e) for e in exercises]

# Workout program endpoints
@api_router.post("/workout-programs", response_model=WorkoutProgram)
async def create_workout_program(
    program_data: WorkoutProgramCreate,
    current_user: dict = Depends(require_trainer)
):
    """Create workout program."""
    program = WorkoutProgram(
        trainer_id=current_user["user_id"],
        **program_data.dict()
    )
    
    await workout_programs_collection.insert_one(program.dict())
    return program

@api_router.get("/workout-programs", response_model=List[WorkoutProgram])
async def get_workout_programs(current_user: dict = Depends(get_current_user)):
    """Get workout programs."""
    if current_user["role"] == "trainer":
        # Trainers see their created programs
        programs = await workout_programs_collection.find(
            {"trainer_id": current_user["user_id"]}
        ).to_list(100)
    else:
        # Clients see their assigned programs or templates
        programs = await workout_programs_collection.find({
            "$or": [
                {"client_id": current_user["user_id"]},
                {"is_template": True}
            ]
        }).to_list(100)
    
    return [WorkoutProgram(**p) for p in programs]

# Calculations endpoints
@api_router.get("/calculations/bmi")
async def calculate_bmi_endpoint(weight: float, height: float):
    """Calculate BMI."""
    bmi = calculate_bmi(weight, height)
    category = get_bmi_category(bmi)
    
    return {
        "bmi": bmi,
        "category": category,
        "ideal_weight_range": calculate_ideal_weight_range(height, "male")  # Default to male, should be from profile
    }

@api_router.get("/calculations/bmr")
async def calculate_bmr_endpoint(
    weight: float,
    height: float,
    age: int,
    gender: str,
    activity_level: str = "moderate"
):
    """Calculate BMR and daily calories."""
    bmr = calculate_bmr(weight, height, age, gender)
    daily_calories = calculate_daily_calories(bmr, activity_level)
    
    return {
        "bmr": bmr,
        "daily_calories": daily_calories,
        "macros": calculate_macros(daily_calories, "maintenance"),
        "water_intake": calculate_water_intake(weight, activity_level)
    }

# Health status endpoint
@api_router.get("/")
async def root():
    """API health check."""
    return {
        "message": "AMR Fitness Coach API is running!",
        "version": "1.0.0",
        "status": "healthy"
    }

# Import route modules
from routes import nutrition, workouts, appointments, ai_coach, uploads, analytics, notifications

# Include all routers
app.include_router(api_router)
app.include_router(nutrition.router, prefix="/api")
app.include_router(workouts.router, prefix="/api")
app.include_router(appointments.router, prefix="/api")
app.include_router(ai_coach.router, prefix="/api")
app.include_router(uploads.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_db_connection()
