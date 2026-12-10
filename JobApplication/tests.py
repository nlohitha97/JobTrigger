from django.contrib.auth.hashers import check_password, make_password
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Admin, AppliedJob, Customer, Job


class ViewApplicationsTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            username='jane-seeker',
            password=make_password('test-pass'),
            email='jane@example.com',
            mobile='5551234567',
            address='12 Example Street',
        )
        self.admin = Customer.objects.create(
            username='hiring-manager',
            password=make_password('admin-pass'),
            email='admin@example.com',
            mobile='5550000000',
            address='Admin office',
        )
        Admin.objects.create(customer=self.admin, is_approved=True)
        session = self.client.session
        session['username'] = self.admin.username
        session.save()
        self.job = self.create_job('Backend Developer')
        AppliedJob.objects.create(
            customer=self.customer,
            job=self.job,
            full_name='Jane Seeker',
            email='jane.applicant@example.com',
            mobile='5559876543',
            qualification='BSc Computer Science',
            experience='2 years',
            cover_letter='I have backend development experience.',
        )

    def create_job(self, title):
        return Job.objects.create(
            job_title=title,
            company_name='Example Company',
            job_role=title,
            experienced_required='2 years',
            job_location='Remote',
            salary='Competitive',
            no_of_openings=1,
            application_deadline=timezone.localdate(),
            required_skills='Python, Django',
            job_description='Build and maintain web applications.',
        )

    def test_admin_dashboard_links_to_all_applications(self):
        response = self.client.get(reverse('admin_home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('view_applications'))

    def test_all_applications_page_shows_candidate_details_and_totals(self):
        second_job = self.create_job('Platform Engineer')
        AppliedJob.objects.create(
            customer=self.customer,
            job=second_job,
            full_name='Jane Seeker',
            email='jane.applicant@example.com',
            mobile='5559876543',
            qualification='BSc Computer Science',
            experience='2 years',
            cover_letter='I have platform engineering experience.',
        )

        response = self.client.get(reverse('view_applications'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Jane Seeker')
        self.assertContains(response, 'jane-seeker')
        self.assertContains(response, '12 Example Street')
        self.assertContains(response, 'jane.applicant@example.com')
        self.assertContains(response, 'BSc Computer Science')
        self.assertContains(response, 'I have backend development experience.')
        self.assertContains(response, '<strong>2</strong>', html=True)
        self.assertContains(response, '<strong>1</strong>', html=True)

    def test_job_applications_route_still_filters_by_job(self):
        second_job = self.create_job('Platform Engineer')
        AppliedJob.objects.create(
            customer=self.customer,
            job=second_job,
            full_name='Jane Seeker',
            email='jane.applicant@example.com',
            mobile='5559876543',
            qualification='BSc Computer Science',
        )

        response = self.client.get(
            reverse('job_applications', args=[self.job.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Backend Developer')
        self.assertNotContains(response, 'Platform Engineer')
        self.assertContains(response, '<strong>1</strong>', html=True)


class AccountAccessTests(TestCase):
    def create_customer(self, username):
        return Customer.objects.create(
            username=username,
            password=make_password('secure-test-password'),
            email=f'{username}@example.com',
            mobile='5551234567',
            address='Test address',
        )

    def test_signup_creates_an_approved_regular_account_with_hashed_password(self):
        response = self.client.post(reverse('signup'), {
            'name': 'new-seeker',
            'password': 'secure-test-password',
            'email_field': 'seeker@example.com',
            'phone': '5551234567',
            'address': 'Test address',
        })

        customer = Customer.objects.get(username='new-seeker')
        self.assertRedirects(response, reverse('open_signin'))
        self.assertFalse(Admin.objects.filter(customer=customer).exists())
        self.assertTrue(check_password('secure-test-password', customer.password))

        response = self.client.post(reverse('signin'), {
            'name': 'new-seeker',
            'password': 'secure-test-password',
        })
        self.assertRedirects(response, reverse('jobseeker_home'))

    def test_admin_username_without_database_approval_cannot_sign_in(self):
        customer = self.create_customer('admin')

        response = self.client.post(reverse('signin'), {
            'name': customer.username,
            'password': 'secure-test-password',
        })

        self.assertRedirects(response, reverse('open_signin'))
        self.assertNotIn('username', self.client.session)

    def test_pending_admin_cannot_sign_in(self):
        customer = self.create_customer('pending-manager')
        Admin.objects.create(customer=customer, is_approved=False)

        response = self.client.post(reverse('signin'), {
            'name': 'pending-manager',
            'password': 'secure-test-password',
        })

        self.assertRedirects(response, reverse('open_signin'))
        self.assertNotIn('username', self.client.session)

    def test_approved_admin_can_sign_in_and_open_admin_dashboard(self):
        customer = self.create_customer('admin')
        Admin.objects.create(customer=customer, is_approved=True)

        response = self.client.post(reverse('signin'), {
            'name': 'admin',
            'password': 'secure-test-password',
        })

        self.assertRedirects(response, reverse('admin_home'))
        dashboard = self.client.get(reverse('admin_home'))
        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, 'admin')

    def test_invalid_password_does_not_create_a_session(self):
        self.create_customer('valid-user')

        response = self.client.post(reverse('signin'), {
            'name': 'valid-user',
            'password': 'incorrect-password',
        })

        self.assertRedirects(response, reverse('open_signin'))
        self.assertNotIn('username', self.client.session)
