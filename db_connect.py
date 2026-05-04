import psycopg2


def db_connect():
    conn = psycopg2.connect(
        dbname="***",
        user="***",
        password="***",
        host='***',
        port="***",
        )
    cursor = conn.cursor()
    return conn, cursor