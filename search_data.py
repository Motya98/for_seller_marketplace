import json
from db_connect import db_connect


def main() -> None:
    """Сбор тестовых данных (озон)
    result: data/urls.json"""

    conn, cursor = db_connect()
    cursor.execute('SELECT url FROM urls_ozon')
    data = {'items': [i[0] for i in cursor.fetchall()][0:480]}
    with open('data/urls.json', 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


if __name__ == '__main__':
    main()
