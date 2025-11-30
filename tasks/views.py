from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView # Import APIView
from django.http import Http404 # Import Http404

from .serializers import TaskSerializer
from .scoring import sort_tasks
from .models import Task

# Create your views here.

@api_view(['POST'])
def analyze_tasks(request):
    if request.method == 'POST':
        tasks_list = []
        strategy = 'Smart Balance'

        # Check if the incoming data is a dictionary (expected format from frontend)
        if isinstance(request.data, dict):
            tasks_list = request.data.get('tasks', [])
            strategy = request.data.get('strategy', 'Smart Balance')
        # If it's a list, assume it's directly a list of tasks (e.g., from a raw Postman body)
        elif isinstance(request.data, list):
            tasks_list = request.data
            # Strategy will remain 'Smart Balance' unless passed as a query parameter (not implemented for this scenario yet)

        serializer = TaskSerializer(data=tasks_list, many=True)
        if serializer.is_valid():
            # Save the tasks to the database
            serializer.save()
            tasks_data = serializer.validated_data
            sorted_and_scored_tasks = sort_tasks(tasks_data, strategy=strategy)
            return Response(sorted_and_scored_tasks, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    return Response({'detail': 'Invalid request method.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

@api_view(['GET'])
def suggest_tasks(request):
    if request.method == 'GET':
        # For now, we will fetch all tasks from the database
        # In a real application, this might involve filtering by user, etc.
        tasks = Task.objects.all()
        serializer = TaskSerializer(tasks, many=True)
        tasks_data = serializer.data

        # Sort tasks using the "Smart Balance" strategy and get the top 3
        sorted_and_scored_tasks = sort_tasks(tasks_data, strategy='Smart Balance')
        top_3_tasks = sorted_and_scored_tasks[:3]

        return Response(top_3_tasks, status=status.HTTP_200_OK)

class TaskDetail(APIView):
    """
    Retrieve, update or delete a task instance.
    """
    def get_object(self, pk):
        try:
            return Task.objects.get(pk=pk)
        except Task.DoesNotExist:
            raise Http404

    def delete(self, request, pk, format=None):
        task = self.get_object(pk)
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
