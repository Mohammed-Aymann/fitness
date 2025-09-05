from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Collections
users_collection = db.users
client_profiles_collection = db.client_profiles
trainer_profiles_collection = db.trainer_profiles
body_measurements_collection = db.body_measurements
fitness_goals_collection = db.fitness_goals
exercises_collection = db.exercises
workout_programs_collection = db.workout_programs
workout_sessions_collection = db.workout_sessions
foods_collection = db.foods
meal_plans_collection = db.meal_plans
nutrition_logs_collection = db.nutrition_logs
appointments_collection = db.appointments
payments_collection = db.payments
progress_entries_collection = db.progress_entries
notifications_collection = db.notifications

async def close_db_connection():
    """Close database connection."""
    client.close()