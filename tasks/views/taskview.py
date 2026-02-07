from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from tasks.models import Task
from tasks.serializers import TaskSerializer


class TaskListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = TaskSerializer(
            Task.objects.filter(user=request.user),
            many=True
        )
        return Response(serializer.data)

    def post(self, request):
        serializer = TaskSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TaskDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_task(self, task_id, user):
        try:
            return Task.objects.get(id=task_id, user=user)
        except Task.DoesNotExist:
            return None

    def response_not_found(self):
        return Response(
            {"error": "Task not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    def get(self, request, task_id):
        task = self.get_task(task_id, request.user)
        if not task:
            return self.response_not_found()
        return Response(TaskSerializer(task).data)

    def put(self, request, task_id):
        task = self.get_task(task_id, request.user)
        if not task:
            return self.response_not_found()

        serializer = TaskSerializer(task, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, task_id):
        task = self.get_task(task_id, request.user)
        if not task:
            return self.response_not_found()

        serializer = TaskSerializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, task_id):
        task = self.get_task(task_id, request.user)
        if not task:
            return self.response_not_found()

        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
