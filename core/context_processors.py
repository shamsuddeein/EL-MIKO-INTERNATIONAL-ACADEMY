from .models import SchoolProfile


def school_context(request):
    return {"school_profile": SchoolProfile.objects.first()}
