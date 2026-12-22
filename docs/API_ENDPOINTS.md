# Ergatta API Endpoints Documentation

**Base URL:** `api.ergatta.com`

This document catalogs all API endpoints discovered from the decompiled APK.

---

## Authentication & User Management

### Accounts
- `GET /accounts/{id}` - Get account information
  - Returns: Account with billing_state, subscription info

- `GET /accounts/{id}/feature_flags` - Get feature flags for account
  - Returns: FeatureFlags object with:
    - `canaryUpdateChannel` (Boolean)
    - `liveRaceUI` (Boolean)
    - `updateChannels` (List<UpdateChannel>)
    - `gameInfinity` (Boolean)
    - `classes` (Boolean)
  - **Authorization bypass vulnerability**: Client trusts these flags without server verification

### Users
- `POST /register` - Register new account
  - Body: AccountRegistration
  - Returns: User

- `POST /users` - Create user profile
  - Body: UserRegistration
  - Returns: User

- `GET /users/{id}` - Get user by ID
  - Returns: User

- `PUT /users/{id}` - Edit user
  - Body: User
  - Returns: User

- `POST /users/{id}/devices` - Register new device for user
  - Body: UserDevice
  - Returns: UserDevice

### Health Check
- `GET /health` - API health check endpoint
  - Returns: Health status

---

## Workouts & Programs

### Workout Catalog
- `GET /workouts` - Get workout list
  - Query params:
    - `filter[]` (array of strings)
    - `sort_by` (string)
    - `limit` (integer)
    - `offset` (integer)
    - `partner` (PartnerName enum)
  - Returns: List<WorkoutApi>

- `GET /workouts/{id}` - Get specific workout by ID
  - Returns: WorkoutApi with full workout definition including intervals

### Deleted Workouts
- `GET /deleted_workouts` - Get deleted workout list
  - Query params: `filter[]`
  - Returns: List<DeletedWorkout>

---

## Workout Results & Sessions

### Starting/Saving Workouts
- `POST /workout_results` - Create new workout session
  - Body: WorkoutResults (userId, workoutId, startTime, etc.)
  - Returns: WorkoutResults with assigned ID
  - **Returns 400 if workoutId is 0**

- `PATCH /workout_results/{id}` - Update workout results
  - Body: WorkoutResults
  - Returns: WorkoutResults

- `DELETE /workout_results/{id}` - Delete workout result

- `PUT /workout_results/{id}/start_time` - Set workout start time
  - Body: SetStartTime

### Interval & Segment Results
- `PUT /workout_results/{id}/intervals/{index}` - Save interval result
  - Body: IntervalResult
  - Returns: IntervalResult

- `PUT /workout_results/{id}/segments/{segment_index}` - Save race segment result
  - Body: SegmentResult
  - Returns: SegmentResult

### Workout History
- `GET /workout_history` - Get user's workout history
  - Query params: QueryMap of options
  - Returns: List<WorkoutRecordApi>

- `GET /workout_history/deleted` - Get deleted workout records
  - Query params: `filter[]`
  - Returns: List<DeletedWorkoutRecord>

- `GET /aggregate_workout_history` - Get aggregate stats/achievements
  - Returns: AggregateWorkoutHistory

- `GET /workout_reporting_detailed` - Get detailed workout results
  - Query params: `filter[]`
  - Returns: List<WorkoutRecordApi>

---

## Racing & Leaderboards

### Race Rankings
- `GET /races/{workout_id}/rankings/personal` - Personal rankings for workout
  - Returns: List<LeaderboardRankingsModel>

- `GET /races/{workout_id}/rankings/friends` - Friend rankings
  - Returns: List<LeaderboardRankingsModel>

- `GET /races/{workout_id}/rankings/community` - Community/global rankings
  - Query params: `workoutResultId` (optional)
  - Returns: List<LeaderboardRankingsModel>

- `GET /races/{id}/rankings/users` - Rankings by specific user IDs
  - Query params: `ids` (comma-separated user IDs)
  - Returns: List<LeaderboardRankingsModel>

- `GET /races/{workout_id}/rankings/featured` - Featured race rankings
  - Query params: `workoutResultId` (optional)
  - Returns: List<LeaderboardRankingsModel>

- `GET /races/{id}/rankings/specific` - Specific race rankings
  - Query params:
    - `workoutResultId`
    - `workout_result_ids` (opponents)
  - Returns: WorkoutRankings

- `GET /races/{id}/rankings/specific/{index}` - Cumulative rankings at segment
  - Path: `index` (segment index)
  - Query params: `workoutResultId`, `workout_result_ids`
  - Returns: WorkoutRankings

### Race Segments
- `GET /races/{id}/segment_rankings/{index}` - Segment rankings
  - Path: `index` (segment index)
  - Query params: `workoutResultId`, `workout_result_ids`
  - Returns: WorkoutRankings

- `GET /workout_results/{id}/segment_rankings` - All segment rankings for result
  - Returns: List<SegmentRanking>

- `GET /races/{workout_id}/segment_results` - Race segment results
  - Query params: `workout_result_ids`
  - Returns: Map<Integer, List<RaceSegmentResult>>

### Race Info
- `GET /races/{workout_id}/stats` - Race statistics
  - Returns: CompetitiveWorkoutStats

- `GET /races/{workout_id}/participants` - Race participants
  - Query params: `duration` (duration in ms)
  - Returns: List<WorkoutParticipant>

- `GET /races/{workout_id}/download_progress` - Download progress for race
  - Query params: `workout_result_ids`
  - Returns: List<WorkoutResultWithMinimalProgress>

- `GET /featured_race_winners` - Featured race winners
  - Query params: `workout_ids` (comma-separated)
  - Returns: List<FeaturedWorkoutRankings>

---

## Personal Records & Favorites

- `GET /personal_records` (PersonalRecordsApi interface exists)
- Favorite workout endpoints (FavoritesApi interface exists)

---

## Calibration

CalibrationApi interface exists with endpoints for user calibration data.

---

## Third-Party Integrations

ThirdPartyIntegrationApi includes:
- Strava integration
- Peloton integration
- Partner workout syncing

Related endpoints likely under `/partner/*` or `/integrations/*`

---

## Challenges

ChallengesApi includes:
- Monthly challenges
- Private challenges
- Opt-in challenges

Challenge endpoints likely under `/challenges/*`

---

## Other Features

### Notifications
- NotificationsApi endpoints (interface exists)

### Recommendations
- RecommendationsRudderApi
- SurveyRudderApi

### Goal Setting
- GoalSettingRudderApi

### Rivals
- RivalsApi

### Leaderboards
- LeaderboardApi (separate from race rankings)

### Push Programs
- PushProgramApi

### Tutorials
- `GET /tutorials/*` (TutorialStatusApi)
- Tutorial series and step tracking

### Device/Serial Number
- DeviceApi for device registration and management

### Release Notes
- ReleaseNotesApi for in-app release notes

### Updates
- UpdateMetadataApi for app/firmware updates

### Infinity Library Campaign
- InfinityCampaignRudderEndpoint

---

## Data Models

### WorkoutResults (POST /workout_results body)
Key fields discovered:
```
- userId (int)
- workoutId (int)
- startTime (string/datetime)
- duration (int) - milliseconds
- activeDistance (int) - millimeters
- inactiveDistance (int)
- maxSpeed (int)
- averageSpeed (int)
- maxPower (int)
- averagePower (float)
- calories (int)
- goalAchievedPercent (float)
- longestStreak (int)
- abandoned (boolean)
- rank (int, optional)
- programResultId (int, optional)
- averageHeartRate (int, optional)
- score (int, optional)
- tokens (int, optional)
- raceTime (int, optional)
- calibration (json string)
- estRaceTime (int, optional)
- racerSelection (json string, optional)
- competitorWorkoutResultIDs (json string, optional)
- placement (int, optional)
- visualStyle (string, optional)
- liveSession (json string, optional)
- calibrationId (int, optional)
- stressScore (int, optional)
- wasPaused (boolean)
- scoreVersion (int)
- starCount (int, optional)
- perkLevelId (int, optional)
- perkBoostUsed (int, optional)
- bonusUsed (json string, optional)
- avgPercentGrade (int, optional)
- netElevation (int, optional)
```

### FeatureFlags
```
- canaryUpdateChannel (Boolean)
- liveRaceUI (Boolean)
- updateChannels (List<UpdateChannel>)
- gameInfinity (Boolean)
- classes (Boolean)
```

### Workout (from catalog)
Key fields:
```
- id (int)
- name (string)
- description (string)
- experience (string) - "Pulse", "Meteor", "Echo", "Vortex", "OpenRow"
- difficulty (string) - "Low", "Moderate", "High", "VeryHigh"
- category (string) - "Conditioning", "Recovery", "Endurance"
- focus (string) - "Hybrid", "Precision"
- duration (int) - milliseconds
- distance (int) - millimeters
- intervals (array) - JSON array of interval objects
- active (boolean)
- featured (boolean)
- isLive (boolean)
- participants (int)
- signups (int)
- best_rank (int)
- stressScore (int)
- modality (string) - "Rower"
- environment (string) - "On Rower"
- classMediaURL (string, optional)
- classThumbnailURL (string, optional)
- instructorName (string, optional)
- instructorThumbnailURL (string, optional)
```

### Interval Structure
```
- target_spm (int) - strokes per minute
- intensity (string) - "Paddle", "Steady", "Race", "Sprint", "Rest"
- type (string) - "Warm-up", "Working", "Rest", "Cool-down"
- target_split (int)
- bonus (object, nullable)
- objective:
  - fixed (string) - "duration" or "distance"
  - duration (int) - milliseconds
  - distance (int) - millimeters
```

---

## Response Format

All Rudder API responses follow this format:
```json
{
  "message": "ok" | "success" | "created" | error message,
  "data": <response data object or array>
}
```

Error responses:
```json
{
  "message": "error message",
  "data": null
}
```

---

## Notes

1. **Authentication**: Retrofit interfaces use Kotlin coroutines (`Continuation`) and some use Retrofit `Call` for synchronous requests
2. **Base URL**: All endpoints are relative to the Rudder API base (api.ergatta.com)
3. **Encoding**: Some query parameters use `encoded = true` in the Retrofit annotation
4. **IDs**: Most IDs are integers, workout_result_ids can be comma-separated strings when querying multiple
5. **Measurements**:
   - Distance: millimeters
   - Duration/Time: milliseconds
   - Speed: units TBD (likely mm/s)
   - Power: watts

---

## Implementation Priority

### Phase 1: Core Functionality
1. ✅ `POST /workout_results` - Already implemented in proxy
2. `GET /workouts` - Serve workout catalog
3. `GET /workouts/{id}` - Single workout lookup
4. `GET /accounts/{id}` - Account info
5. `GET /accounts/{id}/feature_flags` - Feature flags
6. `GET /health` - Health check

### Phase 2: History & Stats
7. `GET /workout_history` - Workout history
8. `PATCH /workout_results/{id}` - Update workout
9. `GET /aggregate_workout_history` - Stats/PRs

### Phase 3: Racing (if desired)
10. Race ranking endpoints
11. Segment tracking endpoints
12. Leaderboard endpoints

### Phase 4: Advanced Features
13. Calibration endpoints
14. Challenges
15. Third-party integrations
16. Live race features
