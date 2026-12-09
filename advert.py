import json
from keyword import iskeyword


class ObjectFields:
    def __init__(self, fields) -> None:
        for name, value in fields.items():
            if iskeyword(name):
                name += '_'
            setattr(self, name, _convert_value(value))


def _convert_value(value: object) -> object:
    if isinstance(value, dict):
        return ObjectFields(value)
    if isinstance(value, list):
        return [_convert_value(item) for item in value]
    return value


class Advert(ObjectFields):
    title: str

    def __init__(self, mapping) -> None:
        if 'title' not in mapping:
            raise ValueError('Нет заголовка')

        fields = dict(mapping)
        self.price = fields.pop('price', 0)
        super().__init__(fields)

    @property
    def price(self) -> int:
        return self._price

    @price.setter
    def price(self, value: int) -> None:
        if value < 0:
            raise ValueError('Цена меньше нуля')
        self._price = value

    def __str__(self) -> str:
        return f'{self.title} | {self.price} ₽'


class ColorizeMixin:
    repr_color_code: int

    def __str__(self) -> str:
        text = super().__str__()
        return f'\x1b[{self.repr_color_code}m{text}\x1b[0m'


class ColoredAdvert(ColorizeMixin, Advert):
    # super вызывает Advert.__str__
    # потому что Advert идёт после миксина
    # в порядке поиска методов
    repr_color_code = 33


class Greeting:
    def __str__(self) -> str:
        return 'Привет!'


class ColoredGreeting(ColorizeMixin, Greeting):
    repr_color_code = 32


def run_checks():
    listing = json.loads('''{
        "title": "Вельш-корги",
        "price": 1000,
        "class": "dogs",
        "location": {"address": "Тишково"},
        "photos": [{"url": "https://example.com/corgi.jpg"}]
    }''')
    ad = Advert(listing)
    assert ad.location.address == 'Тишково'
    assert ad.photos[0].url == 'https://example.com/corgi.jpg'
    assert ad.class_ == 'dogs'
    card = 'Вельш-корги | 1000 ₽'
    assert str(ad) == card
    assert str(ColoredAdvert(listing)) == f'\x1b[33m{card}\x1b[0m'
    assert str(ColoredGreeting()) == '\x1b[32mПривет!\x1b[0m'

    free_ad = Advert({'title': 'Учебник'})
    assert free_ad.price == 0
    free_ad.price = 200
    assert free_ad.price == 200
    assert str(free_ad) == 'Учебник | 200 ₽'

    try:
        Advert({'price': 100})
    except ValueError:
        pass
    else:
        raise AssertionError('Объявление создалось без заголовка')

    try:
        Advert({'title': 'Учебник', 'price': -1})
    except ValueError:
        pass
    else:
        raise AssertionError('Объявление создалось с ценой меньше нуля')

    try:
        free_ad.price = -1
    except ValueError:
        assert free_ad.price == 200
    else:
        raise AssertionError('Удалось поставить цену меньше нуля')


if __name__ == '__main__':
    run_checks()
