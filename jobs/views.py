from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .forms import RegisterForm
from .models import Job, Application, Profile


def home(request):
    jobs = Job.objects.all()

    search = request.GET.get('search')
    location = request.GET.get('location')

    if search:
        jobs = jobs.filter(title__icontains=search)

    if location:
        jobs = jobs.filter(location__icontains=location)

    return render(request, 'home.html', {'jobs': jobs})


def signup(request):
    form = RegisterForm()

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')

    return render(request, 'signup.html', {'form': form})


@login_required
def apply_job(request, id):
    job = Job.objects.get(id=id)

    already = Application.objects.filter(
        user=request.user,
        job=job
    ).exists()

    if already:
        messages.warning(request, "You already applied for this job.")
    else:
        Application.objects.create(
            user=request.user,
            job=job
        )
        messages.success(request, "Applied Successfully!")

    return redirect('/')


@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        if request.FILES.get('resume'):
            profile.resume = request.FILES['resume']
            profile.save()

    return render(request, 'profile.html', {'profile': profile})


@login_required
def dashboard(request):
    applications = Application.objects.filter(user=request.user)

    return render(request, 'dashboard.html', {
        'applications': applications
    })


@staff_member_required
def post_job(request):
    if request.method == 'POST':
        title = request.POST['title']
        company = request.POST['company']
        location = request.POST['location']
        salary = request.POST['salary']
        skills = request.POST['skills']
        description = request.POST['description']

        Job.objects.create(
            owner=request.user,
            title=title,
            company=company,
            location=location,
            salary=salary,
            skills=skills,
            description=description
        )

        return redirect('/')

    return render(request, 'post_job.html')


@login_required
def delete_job(request, id):
    job = Job.objects.get(id=id)

    if job.owner == request.user:
        job.delete()

    return redirect('/')


@login_required
def edit_job(request, id):
    job = Job.objects.get(id=id)

    if job.owner != request.user:
        return redirect('/')

    if request.method == 'POST':
        job.title = request.POST['title']
        job.company = request.POST['company']
        job.location = request.POST['location']
        job.salary = request.POST['salary']
        job.skills = request.POST['skills']
        job.description = request.POST['description']
        job.save()

        return redirect('/')

    return render(request, 'edit_job.html', {'job': job})