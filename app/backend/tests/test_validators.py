import io
import pytest
from wtforms.validators import ValidationError

# <-- correct import path here! -->
from app.backend.forms.validators.validators import FileSizeLimit

class DummyField:
    def __init__(self, data):
        self.data = data

class DummyForm:
    pass

@pytest.mark.parametrize("size_mb,content,should_raise", [
    (1, b"", False),                             # empty file → OK
    (1, b"a" * (1 * 1024 * 1024), False),        # exactly at limit → OK
    (1, b"a" * (1 * 1024 * 1024 + 1), True),     # just over limit → raises
    (2, b"hello", False),                        # small file under 2MB → OK
])
def test_file_size_limit(size_mb, content, should_raise):
    validator = FileSizeLimit(size_mb)
    field = DummyField(io.BytesIO(content) if content is not None else None)
    form = DummyForm()

    if should_raise:
        with pytest.raises(ValidationError) as exc:
            validator(form, field)
        assert f"File size must be less than {size_mb}MB" in str(exc.value)
    else:
        # Move the pointer to simulate read
        # Move the pointer to simulate read (only assert for non-empty content)
        if field.data and len(content) > 0:
            _ = field.data.read(5)
            # If content > 0 bytes, tell() should advance (even if less than 5 bytes)
            assert field.data.tell() > 0

        # Should not raise
        validator(form, field)

        # After validation, pointer resets to 0
        if field.data:
            assert field.data.tell() == 0

def test_file_size_limit_none_data():
    """If field.data is falsy (None), validator should simply return."""
    validator = FileSizeLimit(1)
    form = DummyForm()
    field = DummyField(None)
    # Should not raise
    validator(form, field)
