import typing
import re


def camelcase_to_snakecase(name: str):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def join_dicts(a: dict, b: dict):
    return dict(list(a.items()) + list(b.items()))


def get_class_members(
    _class: type, func: typing.Callable[[str | None], None] | None = None
):
    if func:
        return [func(member) for member in vars(_class).keys() if not "__" in member]

    return [member for member in vars(_class).keys() if not "__" in member]


def merge_dicts(a: dict, b: dict, path: list = []):
    for key in b:
        if key in a:
            if isinstance(a[key], dict) and isinstance(b[key], dict):
                merge_dicts(a[key], b[key], path + [str(key)])
            elif a[key] != b[key]:
                raise Exception("Conflict at " + ".".join(path + [str(key)]))
        else:
            a[key] = b[key]
    return a
