
import sqlite3


def get_api_statistics(url):

    connection = sqlite3.connect("monitoring.db")

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_checks,
            SUM(CASE WHEN status = 'UP' THEN 1 ELSE 0 END),
            SUM(CASE WHEN status = 'DOWN' THEN 1 ELSE 0 END),
            AVG(CASE WHEN status = 'UP' THEN response_time END)
        FROM monitoring_results
        WHERE url = ?
    """, (url,))

    result = cursor.fetchone()

    connection.close()

    total_checks = result[0] or 0
    successful_checks = result[1] or 0
    failed_checks = result[2] or 0
    average_response_time = result[3]

    if total_checks > 0:
        uptime = (successful_checks / total_checks) * 100
    else:
        uptime = 0

    return {
        "url": url,
        "total_checks": total_checks,
        "successful_checks": successful_checks,
        "failed_checks": failed_checks,
        "uptime": round(uptime, 2),
        "average_response_time": round(average_response_time, 2)
        if average_response_time is not None else None
    }


# Test analytics

if __name__ == "__main__":

    urls = [
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://jsonplaceholder.typicode.com/users",
        "https://httpbin.org/status/200",
        "https://httpbin.org/status/404"
    ]

    for url in urls:

        statistics = get_api_statistics(url)

        print("\n========== API STATISTICS ==========")

        for key, value in statistics.items():
            print(key, ":", value)
