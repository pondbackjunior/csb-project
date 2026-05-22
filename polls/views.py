from django.conf import settings
from django.http import HttpResponseRedirect, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.views import generic
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout

from .models import Choice, Question

import logging
logger = logging.getLogger(__name__)


class IndexView(generic.ListView):
    template_name = 'polls/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self):
        return Question.objects.filter(
            pub_date__lte=timezone.now()
        ).order_by('-pub_date')[:5]


class DetailView(generic.DetailView):
    model = Question
    template_name = 'polls/detail.html'

    def get_queryset(self):
        return Question.objects.filter(pub_date__lte=timezone.now())


class ResultsView(generic.DetailView):
    model = Question
    template_name = 'polls/results.html'

# To fix Flaw 5: CSRF, remove @csrf_exempt

@csrf_exempt
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': "You didn't select a choice.",
        })
    else:
        selected_choice.votes += 1
        selected_choice.save()
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))


def search(request):
    query = request.GET.get('q', '')
    results = []
    sql = ''
    if query:
        # To fix Flaw 2: A03 Injection, comment out the 2 lines below this
        sql = "SELECT id, question_text, pub_date, author_id FROM polls_question WHERE question_text LIKE '%" + query + "%' ORDER BY pub_date DESC"
        results = Question.objects.raw(sql)
        # And uncomment the line below this
        # results = Question.objects.filter(question_text__icontains=query).order_by('-pub_date')
    return render(request, 'polls/search.html', {
        'query': query,
        'results': results
    })

def system_info(request):
    # To fix Flaw 4: A05 Security Misconfiguration, uncomment the below 2 lines
    # if not request.user.is_staff:
    #   return HttpResponseForbidden()

    return render(request, 'polls/system_info.html', {
        'debug': settings.DEBUG,
        'csrf_secure': settings.CSRF_COOKIE_SECURE,
        'session_secure': settings.SESSION_COOKIE_SECURE
    })

# To fix Flaw 3: A07 Identification and Authentication failures, add the following decorator to login_view:
# @ratelimit(key='ip', rate='5/m', method='POST', block=False)

def login_view(request):
    message = ''
    if request.method == 'POST':
        if getattr(request, 'limited', False):
            message = 'Too many login attempts. Please try again later.'
        else:
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return HttpResponseRedirect(reverse('polls:index'))
            else:
                # To fix Flaw 3: A07 Identification and Authentication failures, uncomment the line below:
                # logger.warning('Failed login attempt for username: %s from IP: %s', username, request.META.get('REMOTE_ADDR'))
                message = 'Invalid username or password.'
    return render(request, 'polls/login.html', {
        'message': message,
    })


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse('polls:index'))

# To fix Flaw 1: A01 Broken Access Control, add the following decorator to poll_create:
# @login_required

def poll_create(request):
    user = request.user or None
    if request.method == 'POST':
        question_text = request.POST.get('question_text', '')
        question = Question.objects.create(
            question_text=question_text,
            pub_date=timezone.now(),
            author=user
        )
        for index in range(1, 4):
            choice_text = request.POST.get(f'choice_text_{index}', '').strip()
            if choice_text:
                Choice.objects.create(question=question, choice_text=choice_text)
        return HttpResponseRedirect(reverse('polls:detail', args=(question.id,)))
    return render(request, 'polls/poll_form.html', {
        'action': 'Create',
        'question': None,
        'user': user,
    })

def poll_edit(request, pk):
    user = request.user or None
    question = get_object_or_404(Question, pk=pk)
    # To fix Flaw 1: A01 Broken Access Control, uncomment the below 2 lines
    # if question.author != request.user:
    #   return HttpResponseForbidden()
    if request.method == 'POST':
        question.question_text = request.POST.get('question_text', question.question_text)
        question.save()
        new_choice = request.POST.get('new_choice', '').strip()
        if new_choice:
            Choice.objects.create(question=question, choice_text=new_choice)
        return HttpResponseRedirect(reverse('polls:detail', args=(question.id,)))
    return render(request, 'polls/poll_form.html', {
        'action': 'Edit',
        'question': question,
        'user': user,
    })
