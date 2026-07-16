"""
Тесты конфигурации: разбор ADMIN_IDS и структура GIFT_CARDS/MESSAGES.
"""
import pytest

from config.settings import Settings, GIFT_CARDS, MESSAGES


class TestAdminIdsList:
    def test_single_id(self):
        assert Settings(ADMIN_IDS="123456789").admin_ids_list == [123456789]

    def test_multiple_ids(self):
        assert Settings(ADMIN_IDS="1,2,3").admin_ids_list == [1, 2, 3]

    def test_ids_with_whitespace(self):
        assert Settings(ADMIN_IDS=" 1 , 2 ,3 ").admin_ids_list == [1, 2, 3]

    def test_empty_string_returns_empty_list(self):
        assert Settings(ADMIN_IDS="").admin_ids_list == []

    def test_trailing_comma_and_blanks_ignored(self):
        assert Settings(ADMIN_IDS="1,,2,").admin_ids_list == [1, 2]

    def test_invalid_value_returns_empty_list(self):
        assert Settings(ADMIN_IDS="abc,123").admin_ids_list == []


class TestGiftCards:
    def test_expected_regions(self):
        assert set(GIFT_CARDS.keys()) == {"RUB", "USD", "TRY"}

    @pytest.mark.parametrize("region", ["RUB", "USD", "TRY"])
    def test_region_has_name_and_cards(self, region):
        data = GIFT_CARDS[region]
        assert data["name"]
        assert data["cards"]

    @pytest.mark.parametrize("region", ["RUB", "USD", "TRY"])
    def test_every_card_has_price_and_name(self, region):
        for nominal, card in GIFT_CARDS[region]["cards"].items():
            assert isinstance(nominal, int)
            assert isinstance(card["price"], int) and card["price"] > 0
            assert card["name"]

    def test_known_price(self):
        assert GIFT_CARDS["RUB"]["cards"][1000]["price"] == 1350


class TestMessages:
    def test_required_keys_present(self):
        for key in ["welcome", "select_region", "confirm_order", "payment_success"]:
            assert key in MESSAGES

    def test_welcome_supports_bot_name_placeholder(self):
        assert "{bot_name}" in MESSAGES["welcome"]
        assert MESSAGES["welcome"].format(bot_name="X")

    def test_confirm_order_formats(self):
        rendered = MESSAGES["confirm_order"].format(
            region="RUB", amount="1000 ₽", price=1350
        )
        assert "1350" in rendered
