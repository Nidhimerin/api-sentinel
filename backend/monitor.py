
import httpx
import time
import sqlite3

from database import (
    create_table,
    save_result,
    get_all_results,
    create_incidents_table,
    create_incident,
    resolve_incident,
    create_monitored_apis_table,
    add_monitored_api,
    get_monitored_apis
)


# Function to check API status

def check_api(url):

    print("\nChecking API:", url)

    result = {
        "url": url,
        "status": "DOWN",
        "status_code": None,
        "response_time": None,
        "error_type": None
    }

    try:

        start_time = time.perf_counter()

        response = httpx.get(url, timeout=5)

        end_time = time.perf_counter()

        response_time = (end_time - start_time) * 1000

        if response.is_success:
            status = "UP"
            error_type = None
        else:
            status = "DOWN"
            error_type = "HTTP Error"

        result["status"] = status
        result["status_code"] = response.status_code
        result["response_time"] = round(response_time, 2)
        result["error_type"] = error_type

    except httpx.TimeoutException:

        result["error_type"] = "Request Timeout"

    except httpx.ConnectError:

        result["error_type"] = "Connection Failed"

    except httpx.RequestError as error:

        result["error_type"] = "Request Failed"
        print("Error:", error)

    print("Status:", result["status"])
    print("HTTP Status Code:", result["status_code"])
    print("Response Time:", result["response_time"])
    print("Error Type:", result["error_type"])

    return result


# Track API incidents

def track_incident(result):

    url = result["url"]
    status = result["status"]

    connection = sqlite3.connect("monitoring.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM incidents
        WHERE url = ? AND status = 'ONGOING'
        ORDER BY id DESC
        LIMIT 1
    """, (url,))

    ongoing_incident = cursor.fetchone()

    connection.close()

    if status == "DOWN" and ongoing_incident is None:

        create_incident(url)

    elif status == "UP" and ongoing_incident is not None:

        resolve_incident(url)


# Run one monitoring cycle

def monitor_all_apis():

    results = []

    # Get active APIs from the database
    urls = get_monitored_apis()

    if not urls:

        print("No active APIs registered for monitoring.")
        return results

    print("\nTotal active APIs:", len(urls))

    for url in urls:

        result = check_api(url)

        results.append(result)

        save_result(result)

        track_incident(result)

    print("\n========== MONITORING SUMMARY ==========")

    for result in results:
        print(result)

    return results


# Start continuous monitoring


def start_monitoring():

    # Create required database tables
    create_table()
    create_incidents_table()
    create_monitored_apis_table()

    # Add original test APIs if they are not already registered
    initial_urls = [
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://jsonplaceholder.typicode.com/users",
        "https://httpbin.org/status/200",
        "https://httpbin.org/status/404",
        "http://127.0.0.1:8000/status"
    ]

    for url in initial_urls:
        add_monitored_api(url)

    # Select monitoring interval
    print("\nSelect Monitoring Interval:")
    print("1. 10 seconds")
    print("2. 30 seconds")
    print("3. 60 seconds")
    print("4. 5 minutes")

    choice = input("Enter your choice (1-4): ")

    intervals = {
        "1": 10,
        "2": 30,
        "3": 60,
        "4": 300
    }

    interval = intervals.get(choice, 30)

    cycle = 1

    print("\n======================================")
    print("          API SENTINEL STARTED")
    print(f"          Monitoring Interval: {interval} sec")
    print("======================================")

    try:

        while True:

            print(f"\n\n========== MONITORING CYCLE {cycle} ==========")

            monitor_all_apis()

            print(f"\nNext check in {interval} seconds...")

            cycle += 1

            time.sleep(interval)

    except KeyboardInterrupt:

        print("\n\nAPI Sentinel monitoring stopped.")

        records = get_all_results()

        print("Total monitoring records:", len(records))



# Execute program

if __name__ == "__main__":
    start_monitoring()
