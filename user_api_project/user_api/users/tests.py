from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
import io
import csv
from .models import User

class UserUploadAPITestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('user-upload')

    def test_upload_valid_csv(self):
        data = io.StringIO()
        writer = csv.writer(data)
        writer.writerow(['name', 'email', 'age'])
        writer.writerow(['John Doe', 'john@example.com', '30'])
        writer.writerow(['Jane Doe', 'jane@example.com', '25'])
        data.seek(0)

        response = self.client.post(self.url, {'file': io.BytesIO(data.read().encode('utf-8')), 'file.name': 'test.csv'}, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['saved'], 2)
        self.assertEqual(response.data['rejected'], 0)
        self.assertEqual(User.objects.count(), 2)

    def test_upload_invalid_extension(self):
        data = io.StringIO()
        response = self.client.post(self.url, {'file': io.BytesIO(data.read().encode('utf-8')), 'file.name': 'test.txt'}, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_upload_with_errors(self):
        data = io.StringIO()
        writer = csv.writer(data)
        writer.writerow(['name', 'email', 'age'])
        writer.writerow(['', 'invalid_email', '150'])
        writer.writerow(['John Doe', 'john@example.com', '30'])
        writer.writerow(['John Doe', 'john@example.com', '30'])  # Duplicate
        data.seek(0)

        response = self.client.post(self.url, {'file': io.BytesIO(data.read().encode('utf-8')), 'file.name': 'test.csv'}, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['saved'], 1)
        self.assertEqual(response.data['rejected'], 2)
        self.assertEqual(len(response.data['errors']), 2)
        self.assertEqual(User.objects.count(), 1)

    def test_upload_no_file(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)