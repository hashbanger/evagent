from collections.abc import Mapping, Sequence
from datetime import date, datetime


def make_json_serializable(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Mapping):
        return {
            str(key): make_json_serializable(item)
            for key, item in value.items()
        }

    if isinstance(value, Sequence) and not isinstance(
        value, (str, bytes, bytearray)
    ):
        return [make_json_serializable(item) for item in value]

    model_dump = getattr(value, "model_dump", None)
    if callable(model_dump):
        return make_json_serializable(model_dump())

    to_dict = getattr(value, "dict", None)
    if callable(to_dict):
        return make_json_serializable(to_dict())

    return str(value)
