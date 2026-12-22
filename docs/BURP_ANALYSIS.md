# Burp Traffic Analysis - Cross-Reference with Decompiled API

**Analysis Date:** 2026-01-11
**Data Sources:** Burp Suite captures from 2024-08-21 workout sessions

---

## Summary

✅ **Decompiled API documentation is ACCURATE** - All endpoints discovered in the Java code match actual traffic
✅ **Found complete workout session flow with exact request/response formats**
✅ **Discovered authentication mechanism and custom headers**

---

## Authentication & Headers

### JWT Authentication
```
Authorization: Bearer {JWT_TOKEN}
```

**JWT Payload Structure:**
```json
{
  "exp": 1727631584,
  "PartnerClaims": null,
  "Username": "ExampleRower",
  "UserID": 1001
}
```

**Signature:** RS256 (RSA-signed, server would need private key to verify)

### Custom Headers
```
X-Rudder-Version: 33              # API version
X-Seaborn-Flavor: standard        # App flavor/variant
```

### Standard Headers
```
Host: api.ergatta.com
Content-Type: application/json
Accept: application/json
```

---

## Validated Endpoints

### Core Endpoints

#### Health Check
```
GET /health HTTP/2
Host: api.ergatta.com
```

#### User Profile
```
GET /users/{id} HTTP/2
Host: api.ergatta.com
Authorization: Bearer {JWT}
X-Rudder-Version: 33
```
- Seen: `GET /users/1001`
- Seen: `GET /users/1002`

#### Calibration Status
```
GET /calibrated HTTP/2
Host: api.ergatta.com
Authorization: Bearer {JWT}
X-Rudder-Version: 33
```

---

### Workout Catalog

#### Get Workouts with Filters
```
GET /workouts?filter=&filter=active%3Dany&filter=experience%3DPulse%2CRace%2CMeteor%2CVortex%2CEcho%2CInfinity%2CClass&filter=updated_at%3E2024-08-20T15%3A17%3A54.673-07%3A00&sort_by=updated_at%2Cid&limit=30&offset=0 HTTP/2
```

**Query Parameters:**
- `filter[]` - Multiple filter clauses:
  - `active=any` - Include active/inactive
  - `experience=Pulse,Race,Meteor,Vortex,Echo,Infinity,Class` - Workout types
  - `updated_at>2024-08-20T...` - Modified since timestamp
- `sort_by=updated_at,id` - Sort criteria
- `limit=30` - Results per page
- `offset=0` - Pagination offset

#### Get Workout Programs
```
GET /workout_programs?filter=updatedAt%3E2024-07-11T07%3A44%3A38.589-07%3A00 HTTP/2
```

#### Live Workouts
```
GET /live/workouts?includeCompleted=true HTTP/2
```

---

### Favorites & Deleted

#### Favorite Workouts
```
GET /favorite_workouts?filter=updated_at%3E2023-09-30T10%3A39%3A45.779-07%3A00 HTTP/2
```

#### Deleted Workouts
```
GET /deleted_workouts?filter=deleted_at%3E2022-07-27T10%3A54%3A51.396-07%3A00 HTTP/2
```

---

### Workout History

```
GET /workout_history?sort_by=-start_time&limit=100&filter=updated_at%3E2024-08-12T10%3A23%3A53.962-07%3A00&offset=0 HTTP/2
```

**Query Parameters:**
- `sort_by=-start_time` - Descending by start time
- `limit=100` - Max 100 results
- `filter=updated_at>...` - Modified since filter
- `offset=0` - Pagination

---

### Rivals
```
GET /rival_workouts HTTP/2
```

---

### Challenges & Milestones

#### Update Milestones
```
PATCH /milestones HTTP/2
Host: api.ergatta.com
Authorization: Bearer {JWT}
X-Rudder-Version: 33
```

#### Update Challenge Results
```
PATCH /challenges/results?active=false HTTP/2
```

---

## Workout Session Flow (Complete Example)

### Step 1: Create Workout Session

**Request:**
```
POST /workout_results HTTP/2
Host: api.ergatta.com
Authorization: Bearer {JWT}
X-Rudder-Version: 33
X-Seaborn-Flavor: standard
Content-Type: application/json

{
  "userId": 1001,
  "workoutId": 30004,
  "startTime": "2024-09-04T13:49:00",
  "duration": 0,
  "activeDistance": 0,
  "inactiveDistance": 0,
  "maxSpeed": 0,
  "averageSpeed": 0,
  "calories": 0,
  "goalAchievedPercent": 0,
  "longestStreak": 0,
  "abandoned": false,
  "shouldCountForRecalibration": true,
  "wasPaused": false,
  "scoreVersion": 0
}
```

**Response (201 Created):**
```json
{
  "message": "created",
  "data": {
    "id": 1000001,
    "created_at": "2024-09-04T20:49:00.198Z",
    "userId": 1001,
    "workoutId": 30004,
    "startTime": "2024-09-04T13:49:00",
    "updatedAt": "2024-09-04T20:49:00.198691Z",
    "shouldCountForRecalibration": true,
    "duration": 0,
    "activeDistance": 0,
    "inactiveDistance": 0,
    "maxSpeed": 0,
    "maxPower": null,
    "averageSpeed": 0,
    "averagePower": 0,
    "calories": 0,
    "goalAchievedPercent": 0,
    "longestStreak": 0,
    "abandoned": false,
    "rank": null,
    "programResultId": null,
    "averageHeartRate": null,
    "score": null,
    "tokens": null,
    "raceTime": null,
    "calibration": {
      "id": 0,
      "createdAt": "0001-01-01T00:00:00.000Z",
      "workoutResultIds": [],
      "workoutsInCycle": 0,
      "cycleLength": 0
    },
    "estRaceTime": null,
    "racerSelection": null,
    "competitorWorkoutResultIDs": null,
    "placement": null,
    "visualStyle": null,
    "liveSession": null,
    "calibrationId": 385043,
    "stressScore": null,
    "wasPaused": false,
    "scoreVersion": 0,
    "starCount": null,
    "perkLevelId": null,
    "perkBoostUsed": null,
    "bonusUsed": null,
    "avgPercentGrade": null,
    "netElevation": null
  }
}
```

**Error Response (400 Bad Request) - Invalid Workout ID:**
```json
{
  "message": "invalid workout ID: 0",
  "data": null
}
```

---

### Step 2: Save Interval Results

**During workout, each completed interval is submitted:**

```
PUT /workout_results/1000001/intervals/1 HTTP/2
Host: api.ergatta.com
Authorization: Bearer {JWT}
X-Rudder-Version: 33
X-Seaborn-Flavor: standard
Content-Type: application/json

{
  "duration": 45013,
  "distance": 0,
  "isSuccessful": true,
  "averagePower": 0
}
```

**Response:**
```json
{
  "message": "created",
  "data": {
    "workoutResultId": 1000001,
    "index": 1,
    "duration": 45013,
    "distance": 0,
    "isSuccessful": true,
    "avgPercentGrade": null,
    "netElevation": null,
    "averagePower": 0
  }
}
```

**Subsequent intervals:**
```
PUT /workout_results/1000001/intervals/2 HTTP/2
PUT /workout_results/1000001/intervals/3 HTTP/2
PUT /workout_results/1000001/intervals/4 HTTP/2
PUT /workout_results/1000001/intervals/5 HTTP/2
PUT /workout_results/1000001/intervals/6 HTTP/2
PUT /workout_results/1000001/intervals/7 HTTP/2
PUT /workout_results/1000001/intervals/8 HTTP/2
PUT /workout_results/1000001/intervals/9 HTTP/2
```

**Example interval with data:**
```json
{
  "message": "created",
  "data": {
    "workoutResultId": 1000001,
    "index": 2,
    "duration": 120035,
    "distance": 330128,
    "isSuccessful": true,
    "avgPercentGrade": null,
    "netElevation": null,
    "averagePower": 58.231249999999996
  }
}
```

---

### Step 3: Complete Workout

**Final update with complete stats:**

```
PATCH /workout_results/1000001 HTTP/2
Host: api.ergatta.com
Authorization: Bearer {JWT}
X-Rudder-Version: 33
X-Seaborn-Flavor: standard
Content-Type: application/json

{
  "duration": 1257414,
  "activeDistance": 3698200,
  "inactiveDistance": 0,
  "maxSpeed": 3552,
  "averageSpeed": 2939,
  "averagePower": 71.0815336532,
  "calories": 343,
  "goalAchievedPercent": 0,
  "longestStreak": 123,
  "abandoned": true,
  "wasPaused": false,
  "score": 1307,
  "tokens": 503
}
```

---

## Cross-Reference: Decompiled vs Actual Traffic

### ✅ Perfect Matches

| Endpoint | Source | Status |
|----------|--------|--------|
| `POST /workout_results` | Decompiled + Traffic | ✅ VERIFIED |
| `PUT /workout_results/{id}/intervals/{index}` | Decompiled + Traffic | ✅ VERIFIED |
| `PATCH /workout_results/{id}` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /health` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /users/{id}` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /workouts` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /workout_history` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /deleted_workouts` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /favorite_workouts` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /workout_programs` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /live/workouts` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /rival_workouts` | Decompiled + Traffic | ✅ VERIFIED |
| `GET /calibrated` | Traffic Only | ✅ NEW DISCOVERY |
| `PATCH /milestones` | Traffic Only | ✅ NEW DISCOVERY |
| `PATCH /challenges/results` | Decompiled + Traffic | ✅ VERIFIED |

### 📋 Decompiled Only (Not in captures)

These endpoints exist in code but weren't captured in this session:
- `GET /accounts/{id}`
- `GET /accounts/{id}/feature_flags`
- `GET /aggregate_workout_history`
- Racing/leaderboard endpoints
- Third-party integration endpoints
- Device registration endpoints

**Likely reason:** Not triggered during the captured workout session

---

## Data Type Conversions

### Measurements in API
- **Distance:** millimeters (integer)
- **Duration:** milliseconds (integer)
- **Speed:** mm/s (integer)
- **Power:** watts (float/decimal)
- **Timestamps:** ISO 8601 format with timezone

### Examples
```json
{
  "duration": 120035,           // 120.035 seconds
  "distance": 330128,           // 330.128 meters
  "averageSpeed": 2939,         // 2.939 m/s
  "averagePower": 58.23125      // 58.23 watts
}
```

---

## Response Format Standard

All Rudder API responses follow this pattern:

**Success:**
```json
{
  "message": "ok" | "success" | "created",
  "data": { ... } | [ ... ]
}
```

**Error:**
```json
{
  "message": "error description",
  "data": null
}
```

---

## Key Findings for Implementation

### 1. Authentication
- JWT Bearer tokens (RS256 signed)
- Need to implement JWT validation or mock it for testing
- Token contains: `UserID`, `Username`, `exp`, `PartnerClaims`

### 2. Required Headers
```python
headers = {
    "X-Rudder-Version": "33",
    "X-Seaborn-Flavor": "standard",
    "Content-Type": "application/json"
}
```

### 3. Workout Session State Machine
```
1. POST /workout_results (create with initial state)
   ↓
2. PUT /workout_results/{id}/intervals/{index} (for each interval)
   ↓
3. PATCH /workout_results/{id} (final update with complete stats)
```

### 4. Query Parameter Patterns
- Multiple `filter[]` parameters for complex queries
- `sort_by` with comma-separated fields
- `limit` and `offset` for pagination
- Date filters use ISO 8601 format with `>`, `<` operators

### 5. Default Values
When creating workout_results, many fields start at 0 or null:
```json
{
  "duration": 0,
  "activeDistance": 0,
  "maxSpeed": 0,
  "averageSpeed": 0,
  "calories": 0,
  "abandoned": false,
  "wasPaused": false
}
```

### 6. Calibration Object
Always present in workout_results:
```json
{
  "id": 0,
  "createdAt": "0001-01-01T00:00:00.000Z",
  "workoutResultIds": [],
  "workoutsInCycle": 0,
  "cycleLength": 0
}
```

---

## Recommendations

### Phase 1: Core Endpoints (MVP)
1. ✅ `POST /workout_results` - Already working in proxy
2. `GET /health` - Simple health check
3. `GET /users/{id}` - Return mock user data
4. `GET /workouts` - Serve from Ergatta_workouts.json
5. `GET /workout_history` - Query from database

### Phase 2: Workout Session Support
6. `PUT /workout_results/{id}/intervals/{index}` - Save intervals
7. `PATCH /workout_results/{id}` - Update final stats
8. Implement proper response format with "message" and "data"

### Phase 3: Additional Features
9. `GET /favorite_workouts`
10. `GET /deleted_workouts`
11. `GET /calibrated`
12. `PATCH /milestones`

### Phase 4: Authentication
13. Implement JWT validation (or mock it)
14. Extract UserID from token for database queries

---

## Testing Checklist

- [ ] POST /workout_results returns 400 for workoutId = 0
- [ ] POST /workout_results returns 201 with full data structure
- [ ] PUT intervals increments index correctly
- [ ] PATCH updates existing workout_results
- [ ] Query parameters parse correctly (filters, sort_by, limit, offset)
- [ ] Response format always includes "message" and "data"
- [ ] Null/optional fields handled properly
- [ ] Timestamps in ISO 8601 format with timezone
- [ ] Distance/duration values in millimeters/milliseconds

---

## Notes

- **Traffic captured:** August 21, 2024 workout session
- **User:** ExampleRower (ID: 1001)
- **Workout:** ID 30004 "28 Min Silk PJs" (Meteor experience)
- **Result ID:** 1000001
- **Session:** Abandoned mid-workout (not completed)
- **Intervals captured:** 9 intervals with varying durations and distances
