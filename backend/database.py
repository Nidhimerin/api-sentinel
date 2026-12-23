
import sqlite3

# Create database connection
def create_connection():
    connection = sqlite3.connect("monitoring.db")
    return connection

# Create monitoring results table
def create_table():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS monitoring_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            status TEXT,
            status_code INTEGER,
            response_time REAL,
            error_type TEXT,
            checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

# Save monitoring result
def save_result(result):
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO monitoring_results
        (url, status, status_code, response_time, error_type)
        VALUES (?, ?, ?, ?, ?)
    """, (
        result["url"],
        result["status"],
        result["status_code"],
        result["response_time"],
        result["error_type"]
    ))

    connection.commit()
    connection.close()

# Retrieve all monitoring results
def get_all_results():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM monitoring_results
        ORDER BY checked_at DESC
    """)

    results = cursor.fetchall()
    connection.close()

    return results

# Create incidents table
def create_incidents_table():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at TIMESTAMP,
            duration REAL,
            status TEXT DEFAULT 'ONGOING'
        )
    """)

    connection.commit()
    connection.close()

# Create a new incident
def create_incident(url):
    connection = create_connection()
    cursor = connection.cursor()

    # Prevent duplicate ongoing incidents
    cursor.execute("""
        SELECT id
        FROM incidents
        WHERE url = ? AND status = 'ONGOING'
        LIMIT 1
    """, (url,))

    existing_incident = cursor.fetchone()

    if existing_incident:
        connection.close()
        print("An ongoing incident already exists for:", url)
        return False

    cursor.execute("""
        INSERT INTO incidents (url, status)
        VALUES (?, 'ONGOING')
    """, (url,))

    connection.commit()
    connection.close()

    print("New incident created for:", url)
    return True

# Resolve an existing incident when API recovers
def resolve_incident(url):
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM incidents
        WHERE url = ? AND status = 'ONGOING'
        ORDER BY id DESC
        LIMIT 1
    """, (url,))

    incident = cursor.fetchone()

    if incident:
        incident_id = incident[0]

        cursor.execute("""
            UPDATE incidents
            SET resolved_at = CURRENT_TIMESTAMP,
                duration = (
                    (julianday(CURRENT_TIMESTAMP) -
                     julianday(started_at)) * 86400
                ),
                status = 'RESOLVED'
            WHERE id = ?
        """, (incident_id,))

        connection.commit()
        print("Incident resolved for:", url)

    connection.close()

# Close an ongoing incident when API is manually deactivated
def close_incident(url):
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE incidents
        SET resolved_at = CURRENT_TIMESTAMP,
            duration = (
                (julianday(CURRENT_TIMESTAMP) -
                 julianday(started_at)) * 86400
            ),
            status = 'CLOSED'
        WHERE url = ? AND status = 'ONGOING'
    """, (url,))

    closed = cursor.rowcount > 0

    connection.commit()
    connection.close()

    if closed:
        print("Incident closed because API was deactivated:", url)

    return closed

# Create monitored APIs table
def create_monitored_apis_table():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS monitored_apis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Support an older version of the table
    cursor.execute("PRAGMA table_info(monitored_apis)")
    columns = [row[1] for row in cursor.fetchall()]

    if "is_active" not in columns:
        cursor.execute("""
            ALTER TABLE monitored_apis
            ADD COLUMN is_active INTEGER DEFAULT 1
        """)

    connection.commit()
    connection.close()

# Register a new API
def add_monitored_api(url):
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM monitored_apis
        WHERE url = ?
    """, (url,))

    existing_api = cursor.fetchone()

    if existing_api:
        connection.close()
        return False

    cursor.execute("""
        INSERT INTO monitored_apis (url)
        VALUES (?)
    """, (url,))

    connection.commit()
    connection.close()

    return True

# Get active APIs for the monitoring process
def get_monitored_apis():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT url
        FROM monitored_apis
        WHERE is_active = 1
        ORDER BY id
    """)

    results = cursor.fetchall()
    connection.close()

    return [row[0] for row in results]

# Get all registered APIs, including inactive ones
def get_all_monitored_apis():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, url, is_active
        FROM monitored_apis
        ORDER BY id
    """)

    results = cursor.fetchall()
    connection.close()

    return [
        {
            "id": row[0],
            "url": row[1],
            "is_active": bool(row[2])
        }
        for row in results
    ]

# Activate or deactivate an API
def update_api_status(api_id, is_active):
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT url
        FROM monitored_apis
        WHERE id = ?
    """, (api_id,))

    api = cursor.fetchone()

    if not api:
        connection.close()
        return False

    url = api[0]

    cursor.execute("""
        UPDATE monitored_apis
        SET is_active = ?
        WHERE id = ?
    """, (1 if is_active else 0, api_id))

    if not is_active:
        cursor.execute("""
            UPDATE incidents
            SET resolved_at = CURRENT_TIMESTAMP,
                duration = (
                    (julianday(CURRENT_TIMESTAMP) -
                     julianday(started_at)) * 86400
                ),
                status = 'CLOSED'
            WHERE url = ? AND status = 'ONGOING'
        """, (url,))

    connection.commit()
    connection.close()

    return True

# Delete a registered API
def delete_monitored_api(api_id):
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM monitored_apis
        WHERE id = ?
    """, (api_id,))

    deleted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return deleted