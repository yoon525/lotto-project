from django.contrib import admin
from .models import LottoDraw, LottoTicket


@admin.register(LottoDraw)
class LottoDrawAdmin(admin.ModelAdmin):
    list_display = ('draw_number', 'draw_date', 'winning_numbers', 'bonus_number', 'is_drawn')
    list_filter = ('is_drawn',)


@admin.register(LottoTicket)
class LottoTicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'draw', 'numbers', 'is_auto', 'prize_rank', 'prize_amount', 'purchased_at')
    list_filter = ('is_auto', 'prize_rank', 'draw')
    search_fields = ('user__username',)