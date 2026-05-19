from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SignupForm, ChargeForm


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'환영합니다, {user.username}님!')
            return redirect('index')
    else:
        form = SignupForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def charge_view(request):
    if request.method == 'POST':
        form = ChargeForm(request.POST)
        if form.is_valid():
            amount = int(form.cleaned_data['amount'])
            request.user.balance += amount
            request.user.save()
            messages.success(request, f'{amount:,}원이 충전되었습니다.')
            return redirect('index')
    else:
        form = ChargeForm()
    return render(request, 'registration/charge.html', {'form': form})


@login_required
def profile_view(request):
    from lotto.models import LottoTicket
    tickets = LottoTicket.objects.filter(
        user=request.user
    ).select_related('draw').order_by('-purchased_at')[:10]
    return render(request, 'registration/profile.html', {'tickets': tickets})