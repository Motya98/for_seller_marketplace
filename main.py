import json
import requests
import time


def main(data):
    """Точка входа в pipeline"""
    request_data = {
        "items": data['items']
    }

    r = requests.post('http://127.0.0.1:8000/', json=request_data)
    result = r.json()
    print(f"Отправлено: {result}")

    tasks = result.get('tasks', [])
    if not tasks:
        print("Нет задач")
        return

    print("\nОжидание завершения...")
    all_done = False
    all_results = []

    while not all_done:
        all_done = True
        time.sleep(2)

        for task in tasks:
            task_id = task['task_id']
            status_response = requests.get(f'http://127.0.0.1:8000/status/{task_id}')
            status_data = status_response.json()

            status = status_data['status']
            if status == 'SUCCESS':
                result_data = status_data.get('result')
                all_results.append({
                    'vps_id': task['vps_id'],
                    'result': result_data
                })
                print(f"VPS {task['vps_id']}: готово")
            elif status == 'FAILURE':
                print(f"VPS {task['vps_id']}: ошибка")
                all_results.append({
                    'vps_id': task['vps_id'],
                    'result': None,
                    'error': 'FAILURE'
                })
            else:
                print(f"VPS {task['vps_id']}: {status}")
                all_done = False

        if not all_done:
            print("---")

    with open('results.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\nВсе задачи выполнены! Результаты сохранены в results.json")
    print(f"Всего результатов: {len(all_results)}")


if __name__ == '__main__':
    with open('data/urls.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    main(data)
