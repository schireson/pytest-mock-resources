import dataclasses


class DictableCredentials:
    """Make a credentials dataclass usable as `dict(creds)` and `creds[field]`."""

    def __iter__(self):
        for field in dataclasses.fields(self):
            yield (field.name, getattr(self, field.name))

    def __getitem__(self, item):
        return getattr(self, item)
