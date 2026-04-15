import json
from django.http import JsonResponse
from .models import Prompt
import redis

r = redis.Redis(host='redis', port=6379, db=0)

def prompts(request):
    if request.method == "GET":
        return JsonResponse(list(Prompt.objects.values()), safe=False)
    if request.method == "POST":
        data = json.loads(request.body)
        if len(data.get("title","")) < 3:
            return JsonResponse({"error":"Title too short"}, status=400)
        if len(data.get("content","")) < 20:
            return JsonResponse({"error":"Content too short"}, status=400)
        if not (1 <= data.get("complexity",0) <= 10):
            return JsonResponse({"error":"Invalid complexity"}, status=400)
        p = Prompt.objects.create(**data)
        return JsonResponse({"id":str(p.id)})

def prompt_detail(request, id):
    try:
        p = Prompt.objects.get(id=id)
        key = f"prompt:{id}:views"
        views = r.incr(key)
        return JsonResponse({
            "id":str(p.id),
            "title":p.title,
            "content":p.content,
            "complexity":p.complexity,
            "created_at":str(p.created_at),
            "view_count":views
        })
    except Prompt.DoesNotExist:
        return JsonResponse({"error":"Not found"}, status=404)
