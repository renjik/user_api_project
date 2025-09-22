import csv
import io
from django.db import IntegrityError
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .serializers import UserSerializer

class UserUploadAPIView(APIView):
    def post(self, request, *args, **kwargs):
        if 'file' not in request.FILES:
            return Response({"error": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)

        file = request.FILES['file']
        if not file.name.endswith('.csv'):
            return Response({"error": "File must be a CSV."}, status=status.HTTP_400_BAD_REQUEST)

        decoded_file = file.read().decode('utf-8')
        io_string = io.StringIO(decoded_file)
        reader = csv.reader(io_string)

        # Assume first row is header
        next(reader, None)  # Skip header

        saved = 0
        rejected = 0
        errors = []

        for row_num, row in enumerate(reader, start=1):
            if len(row) != 3:
                rejected += 1
                errors.append({"row": row_num, "error": "Invalid number of columns."})
                continue

            data = {
                'name': row[0].strip(),
                'email': row[1].strip(),
                'age': row[2].strip(),
            }

            serializer = UserSerializer(data=data)
            if serializer.is_valid():
                try:
                    serializer.save()
                    saved += 1
                except IntegrityError:
                    rejected += 1
                    errors.append({"row": row_num, "error": "Duplicate email."})
            else:
                rejected += 1
                errors.append({"row": row_num, "errors": serializer.errors})

        response_data = {
            "saved": saved,
            "rejected": rejected,
            "errors": errors
        }

        return Response(response_data, status=status.HTTP_201_CREATED)