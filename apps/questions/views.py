
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.exams.models import Exam
from .forms import ChoiceForm, QuestionForm
from .models import Choice, Question


@login_required
def manage_questions(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id, created_by=request.user)
    questions = exam.questions.prefetch_related("choices")

    if request.method == "POST":
        q_form = QuestionForm(request.POST)
        if q_form.is_valid():
            question = q_form.save(commit=False)
            question.exam = exam
            question.save()
            messages.success(request, "Question added. Now add options below.")
            return redirect("questions:manage_choices", question_id=question.id)
    else:
        next_order = questions.count() + 1
        q_form = QuestionForm(initial={"order": next_order})

    return render(
        request,
        "exams/question_form.html",
        {"exam": exam, "questions": questions, "form": q_form},
    )


@login_required
def manage_choices(request, question_id):
    question = get_object_or_404(Question, pk=question_id, exam__created_by=request.user)
    choices = question.choices.all()

    if request.method == "POST":
        c_form = ChoiceForm(request.POST)
        if c_form.is_valid():
            choice = c_form.save(commit=False)
            choice.question = question
            choice.save()
            messages.success(request, "Option saved.")
            return redirect("questions:manage_choices", question_id=question.id)
    else:
        c_form = ChoiceForm()

    return render(
        request,
        "exams/question_form.html",
        {
            "exam": question.exam,
            "question": question,
            "choices": choices,
            "choice_form": c_form,
        },
    )


@login_required
@require_POST
def delete_choice(request, choice_id):
    choice = get_object_or_404(Choice, pk=choice_id, question__exam__created_by=request.user)
    qid = choice.question_id
    choice.delete()
    messages.info(request, "Option deleted.")
    return redirect("questions:manage_choices", question_id=qid)