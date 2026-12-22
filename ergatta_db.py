import sys, json
from datetime import datetime
from typing import List, Optional, Dict
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

# Define Base class
class Base(DeclarativeBase):
    pass

# Define IntervalResult class
class IntervalResult(Base):
    __tablename__ = "interval_result"
    Id:                     Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    workoutResultId:        Mapped[int] = mapped_column(ForeignKey("workout_history.Id"))
    index:                  Mapped[int]
    duration:               Mapped[int]
    distance:               Mapped[int]
    isSuccessful:           Mapped[bool] = mapped_column(default=True)
    averagePower:           Mapped[float] = mapped_column(default=0.0)
    avgPercentGrade:        Mapped[Optional[int]]
    netElevation:           Mapped[Optional[int]]

# Define Workout class
class workout(Base):
    __tablename__ = "workout"
    Id = 'id' #id is reserved in Python. Small workaround.
    Id:                     Mapped[int] = mapped_column(primary_key=True)
    created_at:             Mapped[str]
    experience:             Mapped[str]
    name:                   Mapped[str]
    description:            Mapped[str]
    active:                 Mapped[Optional[bool]] = mapped_column(default=True)
    updatedAt:              Mapped[str]
    creatorId:              Mapped[Optional[str]]
    difficulty:             Mapped[str]
    intervals:              Mapped[str]
    distance:               Mapped[int]
    duration:               Mapped[int]
    millionMeter:           Mapped[bool] = mapped_column(default=False)
    fixed:                  Mapped[str]
    category:               Mapped[str]
    focus:                  Mapped[str]
    participants:           Mapped[int]
    signups:                Mapped[int]
    best_rank:              Mapped[int]
    featured:               Mapped[bool] = mapped_column(default=False)
    startTime:              Mapped[Optional[str]]
    endTime:                Mapped[Optional[str]]
    isLive:                 Mapped[bool] = mapped_column(default=False)
    liveStartTime:          Mapped[Optional[str]]
    groupId:                Mapped[Optional[str]]
    stressScore:            Mapped[int]
    classic:                Mapped[bool] = mapped_column(default=False)
    modality:               Mapped[str]
    environment:            Mapped[str]
    treadPace:              Mapped[Optional[str]]
    classMediaURL:          Mapped[Optional[str]]
    classThumbnailURL:      Mapped[Optional[str]]
    instructorName:         Mapped[Optional[str]]
    instructorThumbnailURL: Mapped[Optional[str]]

#Define workout_history class
class Workout_History(Base):
    __tablename__ = "workout_history"
    Id = 'id' #id is reserved in Python. Small workaround.
    Id:                     Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    created_at:             Mapped[str]
    userId:                 Mapped[int]
    workoutId:              Mapped[int]
    startTime:              Mapped[str]
    updatedAt:              Mapped[Optional[str]]
    shouldCountForRecalibration:    Mapped[bool] = mapped_column(default=True)
    duration:               Mapped[Optional[int]] = mapped_column(default=0)
    activeDistance:         Mapped[int]
    inactiveDistance:       Mapped[int]
    maxSpeed:               Mapped[int]
    maxPower:               Mapped[Optional[int]] = mapped_column(default=0)
    averageSpeed:           Mapped[int]
    averagePower:           Mapped[float] = mapped_column(default=0.0)
    calories:               Mapped[int]
    goalAchievedPercent:    Mapped[float]
    longestStreak:          Mapped[int]
    abandoned:              Mapped[bool]
    rank:                   Mapped[Optional[int]]
    programResultId:        Mapped[Optional[int]]
    averageHeartRate:       Mapped[Optional[int]]
    score:                  Mapped[Optional[int]]
    tokens:                 Mapped[Optional[int]]
    raceTime:               Mapped[Optional[int]]
    calibration:            Mapped[Optional[str]] = mapped_column(default='{"id":0,"createdAt":"0001-01-01T00:00:00.000Z","workoutResultIds":[],"workoutsInCycle":0,"cycleLength":0}')
    estRaceTime:            Mapped[Optional[int]]
    racerSelection:         Mapped[Optional[str]]
    competitorWorkoutResultIDs: Mapped[Optional[str]]
    placement:              Mapped[Optional[int]]
    visualStyle:            Mapped[Optional[str]]
    liveSession:            Mapped[Optional[str]]
    calibrationId:          Mapped[Optional[int]] = mapped_column(default=385043)
    stressScore:            Mapped[Optional[int]]
    wasPaused:              Mapped[bool] = mapped_column(default=False)
    scoreVersion:           Mapped[int] = mapped_column(default=0)
    starCount:              Mapped[Optional[int]]
    perkLevelId:            Mapped[Optional[int]]
    perkBoostUsed:          Mapped[Optional[int]]
    bonusUsed:              Mapped[Optional[str]]
    avgPercentGrade:        Mapped[Optional[int]]
    netElevation:           Mapped[Optional[int]]

#Define calibration class
class Calibration(Base):
    __tablename__ = "calibration"
    Id:                     Mapped[int] = mapped_column(primary_key=True)
    createdAt:              Mapped[str]
    workoutResultIds:       Mapped[str]
    workoutsInCycle:        Mapped[int]
    cycleLength:            Mapped[int]

#Define custom workout class for user-created workouts
class CustomWorkout(Base):
    __tablename__ = "custom_workout"
    Id:                     Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    userId:                 Mapped[int]
    experience:             Mapped[str]
    name:                   Mapped[str]
    intervals:              Mapped[str]  # JSON array of interval objects
    duration:               Mapped[int]  # Total duration in milliseconds
    distance:               Mapped[int]  # Total distance in millimeters
    difficulty:             Mapped[str] = mapped_column(default="Moderate")
    created_at:             Mapped[str]
    updatedAt:              Mapped[str]

# Connect the engine to the database
engine = create_engine("sqlite+pysqlite:///ergatta.db")

# Generate the schema
Base.metadata.create_all(engine)

# Put data into the workout table
def addNewWorkoutRecord(requestBody):
    data=json.loads(requestBody) #convert the string object to json
    with Session(engine) as session:
        workout_session = Workout_History(
                        userId = data["userId"],
                        workoutId = data["workoutId"],
                        created_at = str(datetime.now()),
                        startTime = data["startTime"],
                        updatedAt = str(datetime.now()),
                        calibration = '{"id":0,"createdAt":"0001-01-01T00:00:00.000Z","workoutResultIds":[],"workoutsInCycle":0,"cycleLength":0}',
                        duration = data["duration"],
                        activeDistance = data["activeDistance"],
                        inactiveDistance = data["inactiveDistance"],
                        maxSpeed = data["maxSpeed"],
                        averageSpeed = data["averageSpeed"],
                        calories = data["calories"],
                        goalAchievedPercent = data["goalAchievedPercent"],
                        longestStreak = data["longestStreak"],
                        abandoned = data["abandoned"],
                        shouldCountForRecalibration = data["shouldCountForRecalibration"],
                        wasPaused = data["wasPaused"],
                        scoreVersion = data["scoreVersion"]
                        )
		#print(workout_session)
        session.add(workout_session)
        session.flush()
        result = workout_session.Id
        session.commit()
    return result

def retrieveWorkoutRecord(workout_id):
    with Session(engine) as session:
        stmt = select(Workout_History).where(Workout_History.Id == workout_id)
        workoutRecord = session.scalars(stmt).first()
                #note about this next section. The f' string here uses the workoutRecord object that's returned to help build the json blob that needs to be sent back to the machine.
        if workoutRecord:
            result = '{'+f'"id":{workoutRecord.Id!s},"created_at":"{workoutRecord.created_at!s}","userId":{workoutRecord.userId!s},"workoutId":{workoutRecord.workoutId!s},"startTime":"{workoutRecord.startTime!s}","updatedAt":"{workoutRecord.updatedAt!s}","shouldCountForRecalibration":{workoutRecord.shouldCountForRecalibration!s},"duration":{workoutRecord.duration!s},"activeDistance":{workoutRecord.activeDistance!s},"inactiveDistance":{workoutRecord.inactiveDistance!s},"maxSpeed":{workoutRecord.maxSpeed!s},"maxPower":{workoutRecord.maxPower!s},"averageSpeed":{workoutRecord.averageSpeed!s},"averagePower":{workoutRecord.averagePower!s},"calories":{workoutRecord.calories!s},"goalAchievedPercent":{workoutRecord.goalAchievedPercent!s},"longestStreak":{workoutRecord.longestStreak!s},"abandoned":{workoutRecord.abandoned!s},"rank":{workoutRecord.rank!s},"programResultId":{workoutRecord.programResultId!s},"averageHeartRate":{workoutRecord.averageHeartRate!s},"score":{workoutRecord.score!s},"tokens":{workoutRecord.tokens!s},"raceTime":{workoutRecord.raceTime!s},"calibration":{workoutRecord.calibration!s},"estRaceTime":{workoutRecord.estRaceTime!s},"racerSelection":{workoutRecord.racerSelection!s},"competitorWorkoutResultIDs":{workoutRecord.competitorWorkoutResultIDs!s},"placement":{workoutRecord.placement!s},"visualStyle":{workoutRecord.visualStyle!s},"liveSession":{workoutRecord.liveSession!s},"calibrationId":{workoutRecord.calibrationId!s},"stressScore":{workoutRecord.stressScore!s},"wasPaused":{workoutRecord.wasPaused!s},"scoreVersion":{workoutRecord.scoreVersion!s},"starCount":{workoutRecord.starCount!s},"perkLevelId":{workoutRecord.perkLevelId!s},"perkBoostUsed":{workoutRecord.perkBoostUsed!s},"bonusUsed":{workoutRecord.bonusUsed!s},"avgPercentGrade":{workoutRecord.avgPercentGrade!s},"netElevation":{workoutRecord.netElevation!s}' + '}'
            session.close()
            return result
# Add interval result for a workout
def addIntervalResult(workout_result_id, index, requestBody):
    data = json.loads(requestBody)
    with Session(engine) as session:
        interval = IntervalResult(
            workoutResultId=workout_result_id,
            index=index,
            duration=data.get("duration", 0),
            distance=data.get("distance", 0),
            isSuccessful=data.get("isSuccessful", True),
            averagePower=data.get("averagePower", 0.0),
            avgPercentGrade=data.get("avgPercentGrade"),
            netElevation=data.get("netElevation")
        )
        session.add(interval)
        session.commit()

        # Build response data
        result = {
            "workoutResultId": workout_result_id,
            "index": index,
            "duration": interval.duration,
            "distance": interval.distance,
            "isSuccessful": interval.isSuccessful,
            "avgPercentGrade": interval.avgPercentGrade,
            "netElevation": interval.netElevation,
            "averagePower": interval.averagePower
        }
        return result

def updateWorkoutRecord(workout_id, requestBody):
    data = json.loads(requestBody)
    with Session(engine) as session:
        stmt = select(Workout_History).where(Workout_History.Id == workout_id)
        record = session.scalars(stmt).first()

        if not record:
            return None

        # Update fields from request body
        if "duration" in data:
            record.duration = data["duration"]
        if "activeDistance" in data:
            record.activeDistance = data["activeDistance"]
        if "inactiveDistance" in data:
            record.inactiveDistance = data["inactiveDistance"]
        if "maxSpeed" in data:
            record.maxSpeed = data["maxSpeed"]
        if "maxPower" in data:
            record.maxPower = data["maxPower"]
        if "averageSpeed" in data:
            record.averageSpeed = data["averageSpeed"]
        if "averagePower" in data:
            record.averagePower = data["averagePower"]
        if "calories" in data:
            record.calories = data["calories"]
        if "goalAchievedPercent" in data:
            record.goalAchievedPercent = data["goalAchievedPercent"]
        if "longestStreak" in data:
            record.longestStreak = data["longestStreak"]
        if "abandoned" in data:
            record.abandoned = data["abandoned"]
        if "rank" in data:
            record.rank = data["rank"]
        if "score" in data:
            record.score = data["score"]
        if "tokens" in data:
            record.tokens = data["tokens"]
        if "raceTime" in data:
            record.raceTime = data["raceTime"]
        if "estRaceTime" in data:
            record.estRaceTime = data["estRaceTime"]
        if "stressScore" in data:
            record.stressScore = data["stressScore"]
        if "wasPaused" in data:
            record.wasPaused = data["wasPaused"]
        if "starCount" in data:
            record.starCount = data["starCount"]
        if "avgPercentGrade" in data:
            record.avgPercentGrade = data["avgPercentGrade"]
        if "netElevation" in data:
            record.netElevation = data["netElevation"]

        record.updatedAt = str(datetime.now())
        session.commit()

        # Return the updated record ID
        return record.Id

def create_initial_calibration(user_id: int) -> int:
    """Create a new calibration record for a user"""
    with Session(engine) as session:
        # Check if calibration already exists
        existing = session.scalars(
            select(Calibration).where(Calibration.Id == 0)
        ).first()

        if existing:
            return existing.Id

        calibration = Calibration(
            Id=0,
            createdAt=str(datetime.now()),
            workoutResultIds="[]",
            workoutsInCycle=0,
            cycleLength=0
        )
        session.add(calibration)
        session.flush()
        session.commit()
        return calibration.Id

def get_calibration(user_id: int) -> Dict:
    """Retrieve calibration object for a user"""
    with Session(engine) as session:
        calibration = session.scalars(
            select(Calibration).where(Calibration.Id == 0)
        ).first()

        if not calibration:
            calibration_id = create_initial_calibration(user_id)
            calibration = session.scalars(
                select(Calibration).where(Calibration.Id == calibration_id)
            ).first()

        if calibration:
            return {
                "id": calibration.Id,
                "createdAt": calibration.createdAt,
                "workoutResultIds": json.loads(calibration.workoutResultIds),
                "workoutsInCycle": calibration.workoutsInCycle,
                "cycleLength": calibration.cycleLength
            }
        return None

def update_cycle_parameters(user_id: int, length: int, workouts: int) -> Dict:
    """Update cycle parameters for a user"""
    with Session(engine) as session:
        calibration = session.scalars(
            select(Calibration).where(Calibration.Id == 0)
        ).first()

        if not calibration:
            calibration_id = create_initial_calibration(user_id)
            calibration = session.scalars(
                select(Calibration).where(Calibration.Id == calibration_id)
            ).first()

        if calibration:
            calibration.cycleLength = length
            calibration.workoutsInCycle = workouts
            session.commit()

            return {
                "id": calibration.Id,
                "createdAt": calibration.createdAt,
                "workoutResultIds": json.loads(calibration.workoutResultIds),
                "workoutsInCycle": calibration.workoutsInCycle,
                "cycleLength": calibration.cycleLength
            }
        return None

def add_workout_result(user_id: int, workout_result_id: int) -> Dict:
    """Add workout result ID to user's calibration tracking"""
    with Session(engine) as session:
        calibration = session.scalars(
            select(Calibration).where(Calibration.Id == 0)
        ).first()

        if not calibration:
            calibration_id = create_initial_calibration(user_id)
            calibration = session.scalars(
                select(Calibration).where(Calibration.Id == calibration_id)
            ).first()

        if calibration:
            workout_ids = json.loads(calibration.workoutResultIds) if calibration.workoutResultIds != "[]" else []
            workout_ids.append(workout_result_id)

            calibration.workoutResultIds = json.dumps(workout_ids)
            session.commit()

            return {
                "id": calibration.Id,
                "createdAt": calibration.createdAt,
                "workoutResultIds": json.loads(calibration.workoutResultIds),
                "workoutsInCycle": calibration.workoutsInCycle,
                "cycleLength": calibration.cycleLength
            }
        return None

# Custom workout ID offset - ensures no collision with Ergatta catalog workouts
CUSTOM_WORKOUT_ID_OFFSET = 90000

def create_custom_workout(user_id: int, request_data: Dict) -> Dict:
    """Create a custom workout from user request"""
    now = datetime.now().isoformat() + "Z"
    experience = request_data.get("experience", "OpenRow")

    # Handle two formats: intervals-based or simple objective
    intervals = request_data.get("intervals", [])
    objective = request_data.get("objective")

    if objective and not intervals:
        # Simple preset format - create single interval from objective
        interval = {
            "intensity": "Steady",
            "type": "Working",
            "objective": objective
        }
        intervals = [interval]

    # Calculate total duration and distance from intervals
    total_duration = 0
    total_distance = 0
    for interval in intervals:
        obj = interval.get("objective", {})
        if obj.get("objectiveType") == "Duration":
            total_duration += obj.get("duration", 0)
        elif obj.get("objectiveType") == "Distance":
            total_distance += obj.get("distance", 0)

    # Determine difficulty based on interval intensity
    intensities = [i.get("intensity", "Steady") for i in intervals]
    if "Sprint" in intensities:
        difficulty = "Hard"
    elif "Race" in intensities:
        difficulty = "Moderate"
    else:
        difficulty = "Easy"

    with Session(engine) as session:
        custom_workout = CustomWorkout(
            userId=user_id,
            experience=experience,
            name="Open Row Workout",
            intervals=json.dumps(intervals),
            duration=total_duration,
            distance=total_distance,
            difficulty=difficulty,
            created_at=now,
            updatedAt=now
        )
        session.add(custom_workout)
        session.flush()
        workout_id = custom_workout.Id + CUSTOM_WORKOUT_ID_OFFSET
        session.commit()

        # Build full workout response matching Ergatta API format
        return build_workout_response(workout_id, custom_workout, intervals)

def build_workout_response(workout_id: int, custom_workout, intervals: List) -> Dict:
    """Build a workout response matching Ergatta API format"""
    # Convert intervals to API format
    api_intervals = []
    for i, interval in enumerate(intervals):
        obj = interval.get("objective", {})
        api_interval = {
            "index": i,
            "type": interval.get("type", "Working"),
            "intensity": interval.get("intensity", "Steady"),
            "objective": obj
        }
        api_intervals.append(api_interval)

    return {
        "id": workout_id,
        "created_at": custom_workout.created_at,
        "experience": custom_workout.experience,
        "name": custom_workout.name,
        "description": "Custom workout",
        "active": True,
        "updatedAt": custom_workout.updatedAt,
        "creatorId": str(custom_workout.userId),
        "difficulty": custom_workout.difficulty,
        "intervals": api_intervals,
        "distance": custom_workout.distance,
        "duration": custom_workout.duration,
        "millionMeter": False,
        "fixed": "Distance" if custom_workout.distance > 0 else "Duration",
        "category": "OpenRow",
        "focus": "Endurance",
        "participants": 0,
        "signups": 0,
        "best_rank": 0,
        "featured": False,
        "startTime": None,
        "endTime": None,
        "isLive": False,
        "liveStartTime": None,
        "groupId": None,
        "stressScore": 0,
        "classic": False,
        "modality": "Row",
        "environment": "Water",
        "treadPace": None,
        "classMediaURL": None,
        "classThumbnailURL": None,
        "instructorName": None,
        "instructorThumbnailURL": None
    }

def get_custom_workout(workout_id: int) -> Optional[Dict]:
    """Retrieve a custom workout by ID"""
    db_id = workout_id - CUSTOM_WORKOUT_ID_OFFSET
    with Session(engine) as session:
        workout = session.scalars(
            select(CustomWorkout).where(CustomWorkout.Id == db_id)
        ).first()

        if workout:
            intervals = json.loads(workout.intervals)
            return build_workout_response(workout_id, workout, intervals)
        return None
