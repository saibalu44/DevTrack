import json
from threading import RLock
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Reporter, Issue, CriticalIssue, LowPriorityIssue

lock = RLock()

def read_records(filename):
    path = settings.BASE_DIR / filename
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding='utf-8'))

def save_records(filename, records):
    path = settings.BASE_DIR / filename
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(records, indent=2), encoding='utf-8')
    temp.replace(path)

def error(message, status=400):
    return JsonResponse({'error': message}, status=status)

def handle(request, filename, entity):
    with lock:
        records = read_records(filename)
        if request.method == 'GET':
            record_id = request.GET.get('id')
            if record_id is not None:
                try:
                    record_id = int(record_id)
                except ValueError:
                    return error('Invalid ID')
                for record in records:
                    if record['id'] == record_id:
                        return JsonResponse(record)
                return error(f'{entity} not found', 404)
            if entity == 'Issue' and 'status' in request.GET:
                status = request.GET['status']
                if status not in Issue.STATUSES:
                    return error('Invalid status')
                records = [r for r in records if r['status'] == status]
            return JsonResponse(records, safe=False)
        if request.method != 'POST':
            response = error('Method not allowed', 405)
            response['Allow'] = 'GET, POST'
            return response
        try:
            data = json.loads(request.body)
            if not isinstance(data, dict):
                return error('Expected a JSON object')
            if type(data['id']) is not int:
                return error('ID must be an integer')
            if any(r['id'] == data['id'] for r in records):
                return error('ID already exists')
            if entity == 'Reporter':
                obj = Reporter(**{k: data[k] for k in ('id','name','email','team')})
            else:
                cls = {'critical': CriticalIssue, 'low': LowPriorityIssue}.get(data['priority'], Issue)
                obj = cls(**{k: data[k] for k in ('id','title','description','status','priority','reporter_id')})
            obj.validate()
            if entity == 'Issue':
                if type(obj.reporter_id) is not int:
                    return error('Reporter ID must be an integer')
                if not any(r['id'] == obj.reporter_id for r in read_records('reporters.json')):
                    return error('Reporter not found', 404)
            result = obj.to_dict()
            records.append(result)
            save_records(filename, records)
            response = dict(result)
            if entity == 'Issue':
                response['message'] = obj.describe()
            return JsonResponse(response, status=201)
        except KeyError as exc:
            return error(f'Missing field: {exc.args[0]}')
        except (ValueError, TypeError) as exc:
            return error(str(exc))

@csrf_exempt
def reporters(request):
    return handle(request, 'reporters.json', 'Reporter')

@csrf_exempt
def issues(request):
    return handle(request, 'issues.json', 'Issue')
