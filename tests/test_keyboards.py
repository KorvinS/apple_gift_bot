"""
Тесты построения inline-клавиатур.
"""
from aiogram.types import InlineKeyboardMarkup

from keyboards import main_keyboard as kb
from config.settings import GIFT_CARDS


def _all_buttons(markup: InlineKeyboardMarkup):
    return [btn for row in markup.inline_keyboard for btn in row]


def _callbacks(markup: InlineKeyboardMarkup):
    return [b.callback_data for b in _all_buttons(markup) if b.callback_data]


class TestMainKeyboard:
    def test_returns_markup(self):
        assert isinstance(kb.get_main_keyboard(), InlineKeyboardMarkup)

    def test_contains_expected_callbacks(self):
        cbs = _callbacks(kb.get_main_keyboard())
        assert {"buy_card", "my_orders", "help", "support"} <= set(cbs)


class TestRegionsKeyboard:
    def test_has_button_per_region_plus_back(self):
        markup = kb.get_regions_keyboard()
        cbs = _callbacks(markup)
        for region in GIFT_CARDS:
            assert f"region:{region}" in cbs
        assert "main_menu" in cbs


class TestAmountsKeyboard:
    def test_button_per_amount(self):
        markup = kb.get_amounts_keyboard("RUB")
        cbs = _callbacks(markup)
        for amount in GIFT_CARDS["RUB"]["cards"]:
            assert f"amount:RUB:{amount}" in cbs
        assert "buy_card" in cbs

    def test_unknown_region_only_back_button(self):
        cbs = _callbacks(kb.get_amounts_keyboard("XXX"))
        assert cbs == ["buy_card"]


class TestConfirmKeyboard:
    def test_uses_order_id(self):
        cbs = _callbacks(kb.get_confirm_keyboard("ORD1"))
        assert "pay:ORD1" in cbs
        assert "cancel:ORD1" in cbs


class TestPaymentKeyboard:
    def test_url_and_callbacks(self):
        markup = kb.get_payment_keyboard("https://pay.example/x", "ORD2")
        url_buttons = [b for b in _all_buttons(markup) if b.url]
        assert url_buttons[0].url == "https://pay.example/x"
        cbs = _callbacks(markup)
        assert "check:ORD2" in cbs
        assert "cancel:ORD2" in cbs


class TestSimpleKeyboards:
    def test_back_to_main(self):
        assert "main_menu" in _callbacks(kb.get_back_to_main_keyboard())

    def test_support_keyboard_has_url(self):
        markup = kb.get_support_keyboard("https://t.me/support")
        assert any(b.url == "https://t.me/support" for b in _all_buttons(markup))
        assert "main_menu" in _callbacks(markup)
