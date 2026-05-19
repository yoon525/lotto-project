from django.db import models
from django.conf import settings


class LottoDraw(models.Model):
    draw_number = models.IntegerField(unique=True, verbose_name='회차')
    draw_date = models.DateField(verbose_name='추첨일')
    winning_numbers = models.JSONField(default=list, verbose_name='당첨번호')
    bonus_number = models.IntegerField(null=True, blank=True, verbose_name='보너스번호')
    is_drawn = models.BooleanField(default=False, verbose_name='추첨완료')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-draw_number']
        verbose_name = '로또 회차'
        verbose_name_plural = '로또 회차 목록'

    def __str__(self):
        return f"{self.draw_number}회차"


class LottoTicket(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tickets',
        verbose_name='구매자',
    )
    draw = models.ForeignKey(
        LottoDraw,
        on_delete=models.CASCADE,
        related_name='tickets',
        verbose_name='회차',
    )
    numbers = models.JSONField(verbose_name='선택번호')
    is_auto = models.BooleanField(default=False, verbose_name='자동번호')
    purchased_at = models.DateTimeField(auto_now_add=True, verbose_name='구매일시')
    prize_rank = models.IntegerField(null=True, blank=True, verbose_name='당첨등수')
    prize_amount = models.IntegerField(default=0, verbose_name='당첨금액')
    is_checked = models.BooleanField(default=False, verbose_name='확인여부')

    class Meta:
        ordering = ['-purchased_at']
        verbose_name = '복권'
        verbose_name_plural = '복권 목록'

    def __str__(self):
        return f"[{self.draw}] {self.user.username} - {self.numbers}"