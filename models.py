from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum
import uuid

# Enums for various choices
class UserRole(str, Enum):
    ADMIN = "admin"
    TRAINER = "trainer"
    CLIENT = "client"

class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    VERY_ACTIVE = "very_active"
    EXTREMELY_ACTIVE = "extremely_active"

class GoalType(str, Enum):
    WEIGHT_LOSS = "weight_loss"
    WEIGHT_GAIN = "weight_gain"
    MUSCLE_GAIN = "muscle_gain"
    MAINTENANCE = "maintenance"
    ENDURANCE = "endurance"
    STRENGTH = "strength"

class ExerciseType(str, Enum):
    CARDIO = "cardio"
    STRENGTH = "strength"
    FLEXIBILITY = "flexibility"
    SPORTS = "sports"
    BALANCE = "balance"

class AppointmentStatus(str, Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

# Base User Model
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    password_hash: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    role: UserRole
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    profile_picture: Optional[str] = None

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    role: UserRole

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    profile_picture: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Client Profile Model
class ClientProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    date_of_birth: Optional[date] = None
    gender: Optional[Gender] = None
    height: Optional[float] = None  # in cm
    activity_level: Optional[ActivityLevel] = None
    medical_conditions: Optional[List[str]] = []
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ClientProfileCreate(BaseModel):
    date_of_birth: Optional[date] = None
    gender: Optional[Gender] = None
    height: Optional[float] = None
    activity_level: Optional[ActivityLevel] = None
    medical_conditions: Optional[List[str]] = []
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None

# Trainer Profile Model
class TrainerProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    bio: Optional[str] = None
    certifications: Optional[List[str]] = []
    specializations: Optional[List[str]] = []
    experience_years: Optional[int] = None
    hourly_rate: Optional[float] = None
    languages: Optional[List[str]] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class TrainerProfileCreate(BaseModel):
    bio: Optional[str] = None
    certifications: Optional[List[str]] = []
    specializations: Optional[List[str]] = []
    experience_years: Optional[int] = None
    hourly_rate: Optional[float] = None
    languages: Optional[List[str]] = []

# Body Measurements Model
class BodyMeasurement(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    measurement_date: date = Field(default_factory=date.today)
    weight: Optional[float] = None  # in kg
    body_fat_percentage: Optional[float] = None
    muscle_mass: Optional[float] = None
    chest: Optional[float] = None  # in cm
    waist: Optional[float] = None
    hips: Optional[float] = None
    bicep: Optional[float] = None
    thigh: Optional[float] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class BodyMeasurementCreate(BaseModel):
    measurement_date: Optional[date] = Field(default_factory=date.today)
    weight: Optional[float] = None
    body_fat_percentage: Optional[float] = None
    muscle_mass: Optional[float] = None
    chest: Optional[float] = None
    waist: Optional[float] = None
    hips: Optional[float] = None
    bicep: Optional[float] = None
    thigh: Optional[float] = None
    notes: Optional[str] = None

# Fitness Goals Model
class FitnessGoal(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    goal_type: GoalType
    target_weight: Optional[float] = None
    target_body_fat: Optional[float] = None
    target_date: Optional[date] = None
    description: Optional[str] = None
    is_achieved: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class FitnessGoalCreate(BaseModel):
    goal_type: GoalType
    target_weight: Optional[float] = None
    target_body_fat: Optional[float] = None
    target_date: Optional[date] = None
    description: Optional[str] = None

# Exercise Model
class Exercise(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    exercise_type: ExerciseType
    muscle_groups: List[str] = []
    equipment_needed: Optional[List[str]] = []
    difficulty_level: Optional[int] = Field(None, ge=1, le=5)  # 1-5 scale
    instructions: Optional[List[str]] = []
    image_url: Optional[str] = None
    video_url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ExerciseCreate(BaseModel):
    name: str
    description: Optional[str] = None
    exercise_type: ExerciseType
    muscle_groups: List[str] = []
    equipment_needed: Optional[List[str]] = []
    difficulty_level: Optional[int] = Field(None, ge=1, le=5)
    instructions: Optional[List[str]] = []
    image_url: Optional[str] = None
    video_url: Optional[str] = None

# Workout Program Model
class WorkoutProgram(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    trainer_id: str
    client_id: Optional[str] = None  # None means it's a template
    duration_weeks: int
    workouts_per_week: int
    goal_type: GoalType
    difficulty_level: int = Field(ge=1, le=5)
    is_template: bool = False
    exercises: List[Dict[str, Any]] = []  # Exercise details with sets, reps, etc.
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WorkoutProgramCreate(BaseModel):
    name: str
    description: Optional[str] = None
    client_id: Optional[str] = None
    duration_weeks: int
    workouts_per_week: int
    goal_type: GoalType
    difficulty_level: int = Field(ge=1, le=5)
    is_template: bool = False
    exercises: List[Dict[str, Any]] = []

# Workout Session Model
class WorkoutSession(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    program_id: str
    date: date = Field(default_factory=date.today)
    duration_minutes: Optional[int] = None
    exercises_completed: List[Dict[str, Any]] = []
    notes: Optional[str] = None
    calories_burned: Optional[int] = None
    rating: Optional[int] = Field(None, ge=1, le=5)  # Client's rating of the workout
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class WorkoutSessionCreate(BaseModel):
    program_id: str
    date: Optional[date] = Field(default_factory=date.today)
    duration_minutes: Optional[int] = None
    exercises_completed: List[Dict[str, Any]] = []
    notes: Optional[str] = None
    calories_burned: Optional[int] = None
    rating: Optional[int] = Field(None, ge=1, le=5)

# Food Model
class Food(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    brand: Optional[str] = None
    calories_per_100g: float
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    fiber_per_100g: Optional[float] = None
    sugar_per_100g: Optional[float] = None
    sodium_per_100g: Optional[float] = None
    category: Optional[str] = None
    barcode: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class FoodCreate(BaseModel):
    name: str
    brand: Optional[str] = None
    calories_per_100g: float
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    fiber_per_100g: Optional[float] = None
    sugar_per_100g: Optional[float] = None
    sodium_per_100g: Optional[float] = None
    category: Optional[str] = None
    barcode: Optional[str] = None

# Meal Plan Model
class MealPlan(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    client_id: str
    trainer_id: str
    target_calories: int
    target_protein: int
    target_carbs: int
    target_fat: int
    meals: List[Dict[str, Any]] = []  # Meal details with foods and quantities
    start_date: date
    end_date: date
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class MealPlanCreate(BaseModel):
    name: str
    client_id: str
    target_calories: int
    target_protein: int
    target_carbs: int
    target_fat: int
    meals: List[Dict[str, Any]] = []
    start_date: date
    end_date: date
    notes: Optional[str] = None

# Nutrition Log Model
class NutritionLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    date: date = Field(default_factory=date.today)
    meals: List[Dict[str, Any]] = []  # Logged meals with foods and quantities
    total_calories: Optional[float] = None
    total_protein: Optional[float] = None
    total_carbs: Optional[float] = None
    total_fat: Optional[float] = None
    water_intake: Optional[float] = None  # in liters
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class NutritionLogCreate(BaseModel):
    date: Optional[date] = Field(default_factory=date.today)
    meals: List[Dict[str, Any]] = []
    water_intake: Optional[float] = None
    notes: Optional[str] = None

# Appointment Model
class Appointment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    trainer_id: str
    client_id: str
    date: date
    start_time: str  # HH:MM format
    end_time: str
    service_type: str  # personal training, consultation, etc.
    status: AppointmentStatus = AppointmentStatus.SCHEDULED
    price: Optional[float] = None
    notes: Optional[str] = None
    location: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class AppointmentCreate(BaseModel):
    trainer_id: str
    client_id: str
    date: date
    start_time: str
    end_time: str
    service_type: str
    price: Optional[float] = None
    notes: Optional[str] = None
    location: Optional[str] = None

# Payment Model
class Payment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    trainer_id: Optional[str] = None
    appointment_id: Optional[str] = None
    amount: float
    currency: str = "USD"
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None
    status: PaymentStatus = PaymentStatus.PENDING
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class PaymentCreate(BaseModel):
    trainer_id: Optional[str] = None
    appointment_id: Optional[str] = None
    amount: float
    currency: str = "USD"
    payment_method: Optional[str] = None
    description: Optional[str] = None

# Progress Tracking Model
class ProgressEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    date: date = Field(default_factory=date.today)
    weight: Optional[float] = None
    body_fat: Optional[float] = None
    muscle_mass: Optional[float] = None
    energy_level: Optional[int] = Field(None, ge=1, le=10)
    mood: Optional[int] = Field(None, ge=1, le=10)
    sleep_hours: Optional[float] = None
    notes: Optional[str] = None
    photos: Optional[List[str]] = []  # URLs to progress photos
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ProgressEntryCreate(BaseModel):
    date: Optional[date] = Field(default_factory=date.today)
    weight: Optional[float] = None
    body_fat: Optional[float] = None
    muscle_mass: Optional[float] = None
    energy_level: Optional[int] = Field(None, ge=1, le=10)
    mood: Optional[int] = Field(None, ge=1, le=10)
    sleep_hours: Optional[float] = None
    notes: Optional[str] = None
    photos: Optional[List[str]] = []

# Notification Model
class Notification(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    message: str
    type: str  # workout_reminder, appointment, achievement, etc.
    is_read: bool = False
    scheduled_for: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class NotificationCreate(BaseModel):
    user_id: str
    title: str
    message: str
    type: str
    scheduled_for: Optional[datetime] = None