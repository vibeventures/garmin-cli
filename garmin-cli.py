#!/usr/bin/env python3
"""Garmin Connect CLI - AI-friendly tool for querying Garmin data

This tool provides access to Garmin Connect fitness data via command line.
All commands output JSON by default for easy parsing by AI agents.

Authentication:
  Set GARMIN_EMAIL and GARMIN_PASSWORD environment variables
  Or use interactive prompt
  Tokens are cached in ~/.garminconnect/ for reuse

Examples:
  garmin-cli activities --last 7
  garmin-cli stats --date 2026-02-10
  garmin-cli sleep --date today
  garmin-cli hr --date today
  garmin-cli body-battery
  garmin-cli training-status
"""

import argparse
import json
import sys
import os
import getpass # For secure password input from keyboard
from datetime import date, timedelta

# Try importing garminconnect, provide error if not found
try:
    from garminconnect import Garmin
except ImportError:
    print("Error: 'garminconnect' library not found.")
    print("Please install it using: pip install garminconnect")
    sys.exit(1)


def get_client():
    """
    Get authenticated Garmin client.
    Prioritizes GARMIN_EMAIL and GARMIN_PASSWORD environment variables.
    If not set, it prompts interactively for credentials.
    Leverages the garminconnect library's automatic token caching (~/.garminconnect/).
    """
    email = os.getenv('GARMIN_EMAIL')
    password = os.getenv('GARMIN_PASSWORD')

    # If env vars are not set, prompt interactively
    if not email:
        email = input("Enter Garmin Connect email (or set GARMIN_EMAIL env var): ")
    if not password:
        # Use getpass for secure password input (hides typing)
        password = getpass.getpass("Enter Garmin Connect password (or set GARMIN_PASSWORD env var): ")

    if not email or not password:
        # This check ensures we always have credentials before proceeding
        raise ValueError("Garmin Connect email and password are required. Set environment variables or enter them interactively.")

    try:
        # Instantiate the client with the obtained credentials.
        # The login() method handles the actual authentication and token caching (~/.garminconnect/).
        # If tokens are cached and valid, it should use them. Otherwise, it will re-authenticate.
        client = Garmin(email, password)
        client.login() 
        print("✅ Authenticated with Garmin Connect.") # Confirmation message
        return client
    except Exception as e:
        print(f"❌ Authentication failed: {e}", file=sys.stderr)
        print("Please check your credentials, ensure MFA is handled correctly, or try again.", file=sys.stderr)
        # Re-raising the error to indicate failure
        raise ValueError("Garmin Connect authentication failed.") from e

def parse_date(date_str):
    """Parse date string (today, yesterday, YYYY-MM-DD)"""
    if date_str == 'today':
        return date.today()
    elif date_str == 'yesterday':
        return date.today() - timedelta(days=1)
    else:
        try:
            return date.fromisoformat(date_str)
        except ValueError:
            raise ValueError(f"Invalid date format: {date_str}. Use 'today', 'yesterday', or 'YYYY-MM-DD'.")

def cmd_activities(args):
    """Get recent activities"""
    client = get_client()
    
    end = date.today()
    start = end - timedelta(days=args.last)
    
    try:
        activities = client.get_activities_by_date(
            start.isoformat(),
            end.isoformat()
        )
    except Exception as e:
        print(f"❌ Error fetching activities: {e}", file=sys.stderr)
        sys.exit(1)
    
    if args.summary:
        # Simplified output for AI
        result = []
        for a in activities:
            result.append({
                'date': a.get('startTimeLocal'), # Ensure key exists
                'type': a.get('activityType', {}).get('typeKey', 'unknown'), # Defensive access
                'name': a.get('activityName', 'Unnamed'),
                'duration_minutes': a.get('duration', 0) / 60 if a.get('duration') else None,
                'distance_km': a.get('distance', 0) / 1000 if a.get('distance') else None,
                'avg_hr': a.get('averageHR'),
                'calories': a.get('calories')
            })
        print(json.dumps(result, indent=2))
    else:
        print(json.dumps(activities, indent=2))

def cmd_stats(args):
    """Get daily stats"""
    client = get_client()
    target_date = parse_date(args.date)
    
    try:
        stats = client.get_stats(target_date.isoformat())
    except Exception as e:
        print(f"❌ Error fetching stats for {target_date.isoformat()}: {e}", file=sys.stderr)
        sys.exit(1)
    
    if args.summary:
        result = {
            'date': target_date.isoformat(),
            'steps': stats.get('totalSteps', 0),
            'distance_km': stats.get('totalDistanceMeters', 0) / 1000 if stats.get('totalDistanceMeters') else None,
            'calories': stats.get('activeKilocalories', 0),
            'floors': stats.get('floorsAscended', 0),
            'moderate_intensity_minutes': stats.get('moderateIntensityMinutes', 0),
            'vigorous_intensity_minutes': stats.get('vigorousIntensityMinutes', 0)
        }
        print(json.dumps(result, indent=2))
    else:
        print(json.dumps(stats, indent=2))

def cmd_sleep(args):
    """Get sleep data"""
    client = get_client()
    target_date = parse_date(args.date)
    
    try:
        sleep = client.get_sleep_data(target_date.isoformat())
    except Exception as e:
        print(f"❌ Error fetching sleep data for {target_date.isoformat()}: {e}", file=sys.stderr)
        sys.exit(1)
    
    if args.summary:
        daily = sleep.get('dailySleepDTO', {})
        result = {
            'date': target_date.isoformat(),
            'sleep_hours': daily.get('sleepTimeSeconds', 0) / 3600 if daily.get('sleepTimeSeconds') else None,
            'deep_sleep_hours': daily.get('deepSleepSeconds', 0) / 3600 if daily.get('deepSleepSeconds') else None,
            'light_sleep_hours': daily.get('lightSleepSeconds', 0) / 3600 if daily.get('lightSleepSeconds') else None,
            'rem_sleep_hours': daily.get('remSleepSeconds', 0) / 3600 if daily.get('remSleepSeconds') else None,
            'awake_hours': daily.get('awakeSleepSeconds', 0) / 3600 if daily.get('awakeSleepSeconds') else None,
            'sleep_score': daily.get('sleepScores', {}).get('overall', {}).get('value'),
            'sleep_quality': daily.get('sleepScores', {}).get('overall', {}).get('qualifierKey')
        }
        print(json.dumps(result, indent=2))
    else:
        print(json.dumps(sleep, indent=2))

def cmd_hr(args):
    """Get heart rate data"""
    client = get_client()
    target_date = parse_date(args.date)
    
    try:
        hr = client.get_heart_rates(target_date.isoformat())
    except Exception as e:
        print(f"❌ Error fetching heart rate data for {target_date.isoformat()}: {e}", file=sys.stderr)
        sys.exit(1)
    
    result = {
        'date': target_date.isoformat(),
        'resting_hr': hr.get('restingHeartRate'),
        'max_hr': hr.get('maxHeartRate'),
        'min_hr': hr.get('minHeartRate')
    }
    print(json.dumps(result, indent=2))

def cmd_body_battery(args):
    """Get Body Battery data"""
    client = get_client()
    target_date = parse_date(args.date)
    
    try:
        data = client.get_stats(target_date.isoformat()) # Body battery is part of daily stats endpoint
    except Exception as e:
        print(f"❌ Error fetching body battery data for {target_date.isoformat()}: {e}", file=sys.stderr)
        sys.exit(1)
    
    result = {
        'date': target_date.isoformat(),
        'body_battery_charged': data.get('bodyBatteryChargedValue'),
        'body_battery_drained': data.get('bodyBatteryDrainedValue'),
        'body_battery_highest': data.get('bodyBatteryHighestValue'),
        'body_battery_lowest': data.get('bodyBatteryLowestValue')
    }
    print(json.dumps(result, indent=2))

def cmd_stress(args):
    """Get stress data"""
    client = get_client()
    target_date = parse_date(args.date)
    
    try:
        stress = client.get_stress_data(target_date.isoformat())
    except Exception as e:
        print(f"❌ Error fetching stress data for {target_date.isoformat()}: {e}", file=sys.stderr)
        sys.exit(1)
    
    if args.summary:
        result = {
            'date': target_date.isoformat(),
            'avg_stress': stress.get('avgStressLevel'),
            'max_stress': stress.get('maxStressLevel'),
            'rest_stress': stress.get('restStressAverage')
        }
        print(json.dumps(result, indent=2))
    else:
        print(json.dumps(stress, indent=2))

def cmd_training_status(args):
    """Get training status and readiness"""
    client = get_client()
    target_date = parse_date(args.date)
    
    try:
        status = client.get_training_status(target_date.isoformat())
    except Exception as e:
        print(f"❌ Error fetching training status for {target_date.isoformat()}: {e}", file=sys.stderr)
        sys.exit(1)
    
    result = {
        'date': target_date.isoformat(),
        'training_status': status.get('trainingStatusType'),
        'vo2_max': status.get('vo2MaxValue'),
        'lactate_threshold': status.get('lactateThresholdHeartRate'),
        'seven_day_load': status.get('sevenDayLoad'),
        'fitness_age': status.get('fitnessAge')
    }
    print(json.dumps(result, indent=2))

def cmd_readiness(args):
    """Get training readiness"""
    client = get_client()
    target_date = parse_date(args.date)
    
    try:
        readiness = client.get_training_readiness(target_date.isoformat())
    except Exception as e:
        print(f"❌ Error fetching training readiness for {target_date.isoformat()}: {e}", file=sys.stderr)
        sys.exit(1)
    
    print(json.dumps(readiness, indent=2))

def cmd_workouts(args):
    """Get list of workouts"""
    client = get_client()
    
    try:
        workouts = client.get_workouts()
    except Exception as e:
        print(f"❌ Error fetching workouts: {e}", file=sys.stderr)
        sys.exit(1)
    
    if args.summary:
        result = []
        for w in workouts:
            result.append({
                'workout_id': w.get('workoutId'),
                'name': w.get('workoutName'),
                'sport': w.get('sportType', {}).get('sportTypeKey'),
                'created': w.get('createdDate')
            })
        print(json.dumps(result, indent=2))
    else:
        print(json.dumps(workouts, indent=2))

def cmd_schedule_workout(args):
    """Schedule a workout (requires workout JSON structure)
    
    Example workout JSON structure:
    {
        "workoutName": "10K Run",
        "sportType": {"sportTypeId": 1, "sportTypeKey": "running"},
        "workoutSegments": [
            {
                "segmentOrder": 1,
                "sportType": {"sportTypeId": 1, "sportTypeKey": "running"},
                "workoutSteps": [
                    {
                        "stepOrder": 1,
                        "stepType": {"stepTypeId": 1, "stepTypeKey": "warmup"},
                        "duration": {"durationType": {"durationTypeId": 2}, "durationValue": 600},
                        "targetType": {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target"}
                    }
                ]
            }
        ]
    }
    
    For AI agents: This requires building proper Garmin workout JSON structure.
    See Garmin Connect API documentation for full workout schema.
    """
    client = get_client()
    
    # Read workout JSON from file or stdin
    if args.workout_file:
        try:
            with open(args.workout_file) as f:
                workout_data = json.load(f)
        except FileNotFoundError:
            print(f"❌ Error: Workout file '{args.workout_file}' not found.", file=sys.stderr)
            sys.exit(1)
        except json.JSONDecodeError:
            print(f"❌ Error: Invalid JSON in workout file '{args.workout_file}'.", file=sys.stderr)
            sys.exit(1)
            
    elif args.workout_json:
        try:
            workout_data = json.loads(args.workout_json)
        except json.JSONDecodeError:
            print(f"❌ Error: Invalid JSON string provided.", file=sys.stderr)
            sys.exit(1)
    else:
        # Read from stdin
        try:
            workout_data = json.load(sys.stdin)
        except json.JSONDecodeError:
            print(f"❌ Error: Invalid JSON from stdin.", file=sys.stderr)
            sys.exit(1)
    
    # Upload workout
    try:
        result = client.upload_workout(workout_data)
        print(json.dumps({'status': 'scheduled', 'result': result}, indent=2))
    except Exception as e:
        print(f"❌ Error scheduling workout: {e}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description='Garmin Connect CLI - AI-friendly fitness data tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
        add_help=False # Temporarily disable default help to add version
    )
    parser.add_argument('-v', '--version', action='version', version='%(prog)s ' + VERSION)
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Activities
    act_parser = subparsers.add_parser('activities', help='Get recent activities')
    act_parser.add_argument('--last', type=int, default=7, help='Last N days (default: 7)')
    act_parser.add_argument('--summary', action='store_true', help='Simplified output')
    act_parser.set_defaults(func=cmd_activities)
    
    # Stats
    stats_parser = subparsers.add_parser('stats', help='Get daily stats (steps, calories, etc)')
    stats_parser.add_argument('--date', default='today', help='Date (today, yesterday, YYYY-MM-DD)')
    stats_parser.add_argument('--summary', action='store_true', help='Simplified output')
    stats_parser.set_defaults(func=cmd_stats)
    
    # Sleep
    sleep_parser = subparsers.add_parser('sleep', help='Get sleep data')
    sleep_parser.add_argument('--date', default='today', help='Date (today, yesterday, YYYY-MM-DD)')
    sleep_parser.add_argument('--summary', action='store_true', help='Simplified output')
    sleep_parser.set_defaults(func=cmd_sleep)
    
    # Heart Rate
    hr_parser = subparsers.add_parser('hr', help='Get heart rate data')
    hr_parser.add_argument('--date', default='today', help='Date (today, yesterday, YYYY-MM-DD)')
    hr_parser.set_defaults(func=cmd_hr)
    
    # Body Battery
    bb_parser = subparsers.add_parser('body-battery', help='Get Body Battery data')
    bb_parser.add_argument('--date', default='today', help='Date (today, yesterday, YYYY-MM-DD)')
    bb_parser.set_defaults(func=cmd_body_battery)
    
    # Stress
    stress_parser = subparsers.add_parser('stress', help='Get stress data')
    stress_parser.add_argument('--date', default='today', help='Date (today, yesterday, YYYY-MM-DD)')
    stress_parser.add_argument('--summary', action='store_true', help='Simplified output')
    stress_parser.set_defaults(func=cmd_stress)
    
    # Training Status
    train_parser = subparsers.add_parser('training-status', help='Get training status (VO2 max, fitness age)')
    train_parser.add_argument('--date', default='today', help='Date (today, yesterday, YYYY-MM-DD)')
    train_parser.set_defaults(func=cmd_training_status)
    
    # Readiness
    ready_parser = subparsers.add_parser('readiness', help='Get training readiness')
    ready_parser.add_argument('--date', default='today', help='Date (today, yesterday, YYYY-MM-DD)')
    ready_parser.set_defaults(func=cmd_readiness)
    
    # Workouts
    workouts_parser = subparsers.add_parser('workouts', help='Get list of workouts')
    workouts_parser.add_argument('--summary', action='store_true', help='Simplified output')
    workouts_parser.set_defaults(func=cmd_workouts)
    
    # Schedule Workout
    schedule_parser = subparsers.add_parser('schedule-workout', help='Schedule a workout')
    schedule_parser.add_argument('--workout-file', help='Path to workout JSON file')
    schedule_parser.add_argument('--workout-json', help='Workout JSON string')
    schedule_parser.set_defaults(func=cmd_schedule_workout)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    try:
        args.func(args)
    except Exception as e:
        error = {
            'error': str(e),
            'type': type(e).__name__
        }
        print(json.dumps(error, indent=2), file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
