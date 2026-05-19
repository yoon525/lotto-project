import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from .models import LottoDraw, LottoTicket

TICKET_PRICE = 1000

PRIZE_TABLE = {
    1: 2_000_000_000,
    2: 60_000_000,
    3: 1_500_000,
    4: 50_000,
    5: 5_000,
}


def is_admin(user):
    return user.is_staff


def index(request):
    latest_draw = LottoDraw.objects.filter(is_drawn=True).first()
    upcoming_draw = LottoDraw.objects.filter(is_drawn=False).first()
    return render(request, 'lotto/index.html', {
        'latest_draw': latest_draw,
        'upcoming_draw': upcoming_draw,
    })


@login_required
def buy_ticket(request):
    upcoming_draw = LottoDraw.objects.filter(is_drawn=False).first()
    if not upcoming_draw:
        messages.error(request, '현재 구매 가능한 회차가 없습니다.')
        return redirect('index')

    if request.method == 'POST':
        mode = request.POST.get('mode', 'auto')

        if mode == 'auto':
            count = int(request.POST.get('count', 1))
            if count < 1 or count > 10:
                messages.error(request, '1~10장 사이로 구매 가능합니다.')
                return redirect('buy_ticket')

            total_price = TICKET_PRICE * count
            if request.user.balance < total_price:
                messages.error(request, f'잔액 부족 (필요: {total_price:,}원, 보유: {request.user.balance:,}원)')
                return redirect('buy_ticket')

            with transaction.atomic():
                request.user.balance -= total_price
                request.user.save()
                tickets = []
                for _ in range(count):
                    numbers = sorted(random.sample(range(1, 46), 6))
                    ticket = LottoTicket.objects.create(
                        user=request.user,
                        draw=upcoming_draw,
                        numbers=numbers,
                        is_auto=True,
                    )
                    tickets.append(ticket)

            return render(request, 'lotto/buy_result.html', {
                'tickets': tickets,
                'draw': upcoming_draw,
                'total_price': total_price,
            })

        elif mode == 'manual':
            raw_numbers = request.POST.getlist('numbers')
            try:
                numbers = sorted([int(n) for n in raw_numbers])
            except ValueError:
                messages.error(request, '올바른 번호를 선택해주세요.')
                return redirect('buy_ticket')

            if len(numbers) != 6:
                messages.error(request, '번호 6개를 정확히 선택해주세요.')
                return redirect('buy_ticket')

            if len(set(numbers)) != 6:
                messages.error(request, '중복된 번호가 있습니다.')
                return redirect('buy_ticket')

            if request.user.balance < TICKET_PRICE:
                messages.error(request, f'잔액 부족 (필요: {TICKET_PRICE:,}원)')
                return redirect('buy_ticket')

            with transaction.atomic():
                request.user.balance -= TICKET_PRICE
                request.user.save()
                ticket = LottoTicket.objects.create(
                    user=request.user,
                    draw=upcoming_draw,
                    numbers=numbers,
                    is_auto=False,
                )

            return render(request, 'lotto/buy_result.html', {
                'tickets': [ticket],
                'draw': upcoming_draw,
                'total_price': TICKET_PRICE,
            })

    return render(request, 'lotto/buy.html', {
        'draw': upcoming_draw,
        'ticket_price': TICKET_PRICE,
        'number_range': range(1, 46),
    })


@login_required
def my_tickets(request):
    tickets = LottoTicket.objects.filter(
        user=request.user
    ).select_related('draw').order_by('-purchased_at')
    draws = LottoDraw.objects.filter(tickets__user=request.user).distinct()
    return render(request, 'lotto/my_tickets.html', {
        'tickets': tickets,
        'draws': draws,
    })


@login_required
def check_winning(request):
    unchecked = LottoTicket.objects.filter(
        user=request.user,
        draw__is_drawn=True,
        is_checked=False,
    ).select_related('draw', 'user')

    checked_count = 0
    total_prize = 0

    with transaction.atomic():
        for ticket in unchecked:
            draw = ticket.draw
            my_set = set(ticket.numbers)
            win_set = set(draw.winning_numbers)
            matched = len(my_set & win_set)
            has_bonus = draw.bonus_number in my_set

            if matched == 6:
                rank = 1
            elif matched == 5 and has_bonus:
                rank = 2
            elif matched == 5:
                rank = 3
            elif matched == 4:
                rank = 4
            elif matched == 3:
                rank = 5
            else:
                rank = 0

            amount = PRIZE_TABLE.get(rank, 0)
            ticket.prize_rank = rank
            ticket.prize_amount = amount
            ticket.is_checked = True
            ticket.save()

            if amount > 0:
                ticket.user.balance += amount
                ticket.user.save()
                total_prize += amount

            checked_count += 1

    if checked_count == 0:
        messages.info(request, '확인할 당첨 결과가 없습니다.')
    elif total_prize > 0:
        messages.success(request, f'{checked_count}장 확인 완료! 총 당첨금: {total_prize:,}원')
    else:
        messages.info(request, f'{checked_count}장 확인 완료. 당첨된 복권이 없습니다.')

    return redirect('my_tickets')


def draw_result(request, draw_number):
    draw = get_object_or_404(LottoDraw, draw_number=draw_number, is_drawn=True)
    stats = {rank: draw.tickets.filter(prize_rank=rank).count() for rank in range(1, 6)}
    return render(request, 'lotto/draw_result.html', {
        'draw': draw,
        'stats': stats,
        'prize_table': PRIZE_TABLE,
    })


@user_passes_test(is_admin)
def admin_dashboard(request):
    draws = LottoDraw.objects.all()
    total_tickets = LottoTicket.objects.count()
    total_sales = total_tickets * TICKET_PRICE
    total_prize_paid = LottoTicket.objects.aggregate(
        total=Sum('prize_amount'))['total'] or 0
    pending_draws = LottoDraw.objects.filter(is_drawn=False)
    return render(request, 'lotto/admin_dashboard.html', {
        'draws': draws,
        'pending_draws': pending_draws,
        'total_tickets': total_tickets,
        'total_sales': total_sales,
        'total_prize_paid': total_prize_paid,
    })


@user_passes_test(is_admin)
def admin_create_draw(request):
    if request.method == 'POST':
        try:
            draw_number = int(request.POST.get('draw_number', 0))
            draw_date = request.POST.get('draw_date')
            LottoDraw.objects.create(draw_number=draw_number, draw_date=draw_date)
            messages.success(request, f'{draw_number}회차가 생성되었습니다.')
        except Exception:
            messages.error(request, '올바른 값을 입력해주세요.')
        return redirect('admin_dashboard')

    last_draw = LottoDraw.objects.first()
    next_number = (last_draw.draw_number + 1) if last_draw else 1
    return render(request, 'lotto/admin_create_draw.html', {'next_number': next_number})


@user_passes_test(is_admin)
def admin_draw(request, draw_id):
    draw = get_object_or_404(LottoDraw, id=draw_id, is_drawn=False)
    if request.method == 'POST':
        winning = sorted(random.sample(range(1, 46), 6))
        remaining = [n for n in range(1, 46) if n not in winning]
        bonus = random.choice(remaining)
        draw.winning_numbers = winning
        draw.bonus_number = bonus
        draw.is_drawn = True
        draw.save()
        messages.success(request, f'{draw.draw_number}회차 추첨 완료! 당첨번호: {winning} + 보너스: {bonus}')
    return redirect('admin_dashboard')


@user_passes_test(is_admin)
def admin_sales(request):
    draw_id = request.GET.get('draw')
    tickets_qs = LottoTicket.objects.select_related('user', 'draw').order_by('-purchased_at')
    if draw_id:
        tickets_qs = tickets_qs.filter(draw_id=draw_id)
    draws = LottoDraw.objects.all()
    return render(request, 'lotto/admin_sales.html', {
        'tickets': tickets_qs[:100],
        'draws': draws,
        'draw_id': draw_id,
        'total': tickets_qs.count(),
    })


@user_passes_test(is_admin)
def admin_winners(request):
    draw_id = request.GET.get('draw')
    winners_qs = LottoTicket.objects.filter(
        prize_rank__gt=0
    ).select_related('user', 'draw').order_by('prize_rank', '-draw__draw_number')
    if draw_id:
        winners_qs = winners_qs.filter(draw_id=draw_id)
    draws = LottoDraw.objects.filter(is_drawn=True)
    total_prize = winners_qs.aggregate(total=Sum('prize_amount'))['total'] or 0
    return render(request, 'lotto/admin_winners.html', {
        'winners': winners_qs,
        'draws': draws,
        'draw_id': draw_id,
        'total_prize': total_prize,
    })