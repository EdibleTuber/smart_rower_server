# Ergatta addon for mitmproxy
# Run with: mitmdump -s ergatta_proxy.py

from mitmproxy import http
import re
import os, json
import find_file_regex, ergatta_db, auth
import jwt

# Regex patterns for dynamic workout endpoints
INTERVAL_PATTERN = re.compile(r'^/workout_results/(\d+)/intervals/(\d+)$')
WORKOUT_RESULT_PATTERN = re.compile(r'^/workout_results/(\d+)$')

class ChangeSubStatus:

    def __init__(self):
        pass

    def request(self, flow: http.HTTPFlow) -> None:
        match str(flow.request.host):
            case 'api.ergatta.com' | 'sdk.iad-05.braze.com': # if the host is a target host.
                # Handle login endpoint
                if flow.request.path == '/auth/login' and flow.request.method == 'POST':
                    status, response_data = auth.handle_login(flow.request.text)
                    flow.response = http.Response.make(
                        status,
                        json.dumps(response_data).encode('utf-8'),
                        {"Content-Type": "application/json; charset=utf-8"}
                    )
                    print(f"-----> Login: {response_data.get('data', {}).get('username', 'FAILED') if response_data.get('data') else 'FAILED'} <-----")
                    return

                # Handle GET /calibrated endpoint
                if flow.request.path == '/calibrated' and flow.request.method == 'GET':
                    status, response_data = self.handle_get_calibrated(flow)
                    flow.response = http.Response.make(
                        status,
                        json.dumps(response_data).encode('utf-8'),
                        {"Content-Type": "application/json; charset=utf-8"}
                    )
                    print(f"-----> /calibrated: {response_data}")
                    return

                # Handle POST /calibrated endpoint
                if flow.request.path == '/calibrated' and flow.request.method == 'POST':
                    status, response_data = self.handle_post_calibrated(flow)
                    flow.response = http.Response.make(
                        status,
                        json.dumps(response_data).encode('utf-8'),
                        {"Content-Type": "application/json; charset=utf-8"}
                    )
                    print(f"-----> /calibrated POST: {response_data}")
                    return

                # Handle POST /workouts endpoint - create custom workout
                if flow.request.path == '/workouts' and flow.request.method == 'POST':
                    status, response_data = self.handle_create_workout(flow)
                    flow.response = http.Response.make(
                        status,
                        json.dumps(response_data).encode('utf-8'),
                        {"Content-Type": "application/json; charset=utf-8"}
                    )
                    print(f"-----> Custom workout created: {response_data.get('data', {}).get('id', 'FAILED')}")
                    return

                request_path = str(flow.request.path)
                method = flow.request.method

                # Handle PUT /workout_results/{id}/intervals/{index} - save interval data
                interval_match = INTERVAL_PATTERN.match(request_path)
                if interval_match and method == 'PUT':
                    workout_result_id = int(interval_match.group(1))
                    interval_index = int(interval_match.group(2))
                    interval_data = ergatta_db.addIntervalResult(workout_result_id, interval_index, flow.request.text)
                    response = {"message": "created", "data": interval_data}
                    flow.response = http.Response.make(
                        201,
                        json.dumps(response).encode('utf-8'),
                        {"Content-Type": "application/json; charset=utf-8", "Vary": "Accept-Encoding"},
                    )
                    print(f"-----> Interval {interval_index} saved for workout {workout_result_id} <-----")
                    return

                # Handle PATCH /workout_results/{id} - update workout with final stats
                workout_match = WORKOUT_RESULT_PATTERN.match(request_path)
                if workout_match and method == 'PATCH':
                    workout_id = int(workout_match.group(1))
                    updated_id = ergatta_db.updateWorkoutRecord(workout_id, flow.request.text)
                    if updated_id:
                        result = str('{"message":"ok","data":' + ergatta_db.retrieveWorkoutRecord(updated_id) + '}')
                        result = result.replace('None', 'null')
                        result = result.replace('True', 'true')
                        result = result.replace('False', 'false')
                        flow.response = http.Response.make(
                            200,
                            result.encode('utf-8'),
                            {"Content-Type": "application/json; charset=utf-8", "Vary": "Accept-Encoding"},
                        )
                        print(f"-----> Workout {workout_id} updated <-----")
                    else:
                        flow.response = http.Response.make(
                            404,
                            b'{"message":"workout not found","data":null}',
                            {"Content-Type": "application/json; charset=utf-8"},
                        )
                        print(f"-----> Workout {workout_id} not found <-----")
                    return

                path = request_path.replace("/", "_")       #change / to _ to filter characters we can't use to name files (sanitize input)
                filename = find_file_regex.findFile(path) #search if we have a .json file that matches the path

                if filename:                        #if we have a match, fabricate a response using the .json body from the file
                    response_body = open(filename, "r").read()
                    flow.response = http.Response.make(
                        200,                            # (optional) status code
                        response_body,                  # (optional) content
                        {"Content-Type": "application/json; charset=utf-8"},  # (optional) headers
                    )
                    print("---------------->"+filename+" supplied<-----------------")
                elif request_path == '/workout_results' and method == 'POST' and flow.request.text.find('"workoutId":0,') != -1:        #create workout session record request
                    flow.response = http.Response.make(
                        400,
                        b'{"message":"invalid workout ID: 0","data":null}',
                        {"Content-Type": "application/json; charset=utf-8", "Vary": "Accept-Encoding"},  # (optional) headers
                    )
                    print("----->Bad Request)<------")
                elif request_path == '/workout_results' and method == 'POST':
                        newWorkoutId = ergatta_db.addNewWorkoutRecord(flow.request.text) # call updateTable and pass in the text of the request body
                        result = str('{"message":"created","data":' + ergatta_db.retrieveWorkoutRecord(newWorkoutId) + '}') #retrieve the new record with the id from prior line
                        result = result.replace('None', 'null')   # clean the data. Nones to nulls
                        result = result.replace('True', 'true')
                        result = result.replace('False', 'false')
                        byteResult = result.encode('utf-8')       # byte encode the data.
                        flow.response = http.Response.make(
                            201,
                            byteResult,
                            {"Content-Type": "application/json; charset=utf-8", "Vary": "Accept-Encoding"},  # (optional) headers
                        )
                        print("----->Record created (hopefully)<------")
                else:
                    flow.response = http.Response.make(
                        404,                            # (optional) status code
                        b"Request hasn't been created yet",               # (optional) content
                        {"Content-Type": "text/html"},  # (optional) headers
                    )
                    print("---------------->404 supplied<-----------------")
            case 'www.rockchip.com' | '192.168.1.143' | 'appupdates.ergatta.com': #if the host of the request matches fabricate a 404 response and return it
                flow.response = http.Response.make(
                    404,                            # (optional) status code
                    b"404 not found",               # (optional) content
                    {"Content-Type": "text/html"},  # (optional) headers
                )
            case _:
                flow.response = http.Response.make(
                    404,
                    b"404 Domain not handled",
                    {"Content-Type": "text/html"},
                )
                print("----------------->Domain not Handled<----------------")

    def extract_user_id(self, request):
        """Extract user ID from JWT token in Authorization header"""
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, "No Authorization header provided"

        if not auth_header.startswith("Bearer "):
            return None, "Invalid Authorization header format"

        token = auth_header[7:]  # Remove "Bearer " prefix
        try:
            payload = jwt.decode(
                token,
                "ergatta-local-dev-secret-key",
                algorithms=["HS256"]
            )
            user_id = payload.get("UserID")
            if user_id:
                return user_id, ""
            return None, "No UserID in token payload"
        except jwt.PyJWTError as e:
            return None, f"Invalid token: {str(e)}"

    def handle_get_calibrated(self, flow):
        """Handle GET /calibrated request"""
        user_id, error = self.extract_user_id(flow.request)
        if error:
            return (401, {"message": error, "data": None})

        calibration_data = ergatta_db.get_calibration(user_id)
        if calibration_data:
            return (200, {"message": "ok", "data": calibration_data})
        return (500, {"message": "Failed to retrieve calibration", "data": None})

    def handle_post_calibrated(self, flow):
        """Handle POST /calibrated request"""
        user_id, error = self.extract_user_id(flow.request)
        if error:
            return (401, {"message": error, "data": None})

        try:
            data = json.loads(flow.request.text)
            cycle_length = data.get("cycleLength", 0)
            workouts_in_cycle = data.get("workoutsInCycle", 0)

            calibration_data = ergatta_db.update_cycle_parameters(user_id, cycle_length, workouts_in_cycle)
            if calibration_data:
                return (200, {"message": "ok", "data": calibration_data})
            return (500, {"message": "Failed to update calibration", "data": None})
        except json.JSONDecodeError:
            return (400, {"message": "Invalid request body", "data": None})
        except Exception as e:
            return (500, {"message": str(e), "data": None})

    def handle_create_workout(self, flow):
        """Handle POST /workouts request - create custom workout"""
        user_id, error = self.extract_user_id(flow.request)
        if error:
            return (401, {"message": error, "data": None})

        try:
            data = json.loads(flow.request.text)
            workout_data = ergatta_db.create_custom_workout(user_id, data)
            return (201, {"message": "created", "data": workout_data})
        except json.JSONDecodeError:
            return (400, {"message": "Invalid request body", "data": None})
        except Exception as e:
            return (500, {"message": str(e), "data": None})

addons = [
    ChangeSubStatus()
]
