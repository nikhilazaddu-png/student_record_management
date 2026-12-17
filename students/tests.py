from django.test import TestCase
from django.urls import reverse

from students.models import Student


class StudentViewTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            roll_number='S-100',
            student_name='Alice Example',
            age=20,
            gender='Female',
            department='Computer Science',
            email='alice@example.com',
            phone='0123456789',
            marks='85.50',
        )

    def test_student_list_searches_name_and_roll_number(self):
        response = self.client.get(
            reverse('students:student_list'),
            {'q': 'alice'},
        )
        self.assertContains(response, 'S-100')

        response = self.client.get(
            reverse('students:student_list'),
            {'q': 's-100'},
        )
        self.assertContains(response, 'Alice Example')

    def test_add_and_edit_pages_use_their_expected_templates(self):
        response = self.client.get(reverse('students:add_student'))
        self.assertTemplateUsed(response, 'students/add_student.html')

        response = self.client.get(
            reverse('students:edit_student', args=[self.student.pk])
        )
        self.assertTemplateUsed(response, 'students/edit_student.html')

    def test_add_student_saves_valid_form(self):
        response = self.client.post(
            reverse('students:add_student'),
            {
                'roll_number': 'S-101',
                'student_name': 'Bob Example',
                'age': '19',
                'gender': 'Male',
                'department': 'Mathematics',
                'email': 'bob@example.com',
                'phone': '1234567890',
                'marks': '91.25',
            },
        )

        self.assertRedirects(response, reverse('students:student_list'))
        self.assertTrue(Student.objects.filter(roll_number='S-101').exists())

    def test_edit_student_updates_existing_record(self):
        response = self.client.post(
            reverse('students:edit_student', args=[self.student.pk]),
            {
                'roll_number': 'S-100',
                'student_name': 'Alice Updated',
                'age': '21',
                'gender': 'Female',
                'department': 'Physics',
                'email': 'alice@example.com',
                'phone': '0123456789',
                'marks': '90.00',
            },
        )

        self.assertRedirects(response, reverse('students:student_list'))
        self.student.refresh_from_db()
        self.assertEqual(self.student.student_name, 'Alice Updated')
        self.assertEqual(self.student.department, 'Physics')

    def test_delete_confirmation_does_not_delete_until_post(self):
        delete_url = reverse('students:delete_student', args=[self.student.pk])

        response = self.client.get(delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Delete student?')
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse('students:student_list'))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())
