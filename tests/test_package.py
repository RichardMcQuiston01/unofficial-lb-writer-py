import re

import unofficial_lb_writer


def test_version_is_semver() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", unofficial_lb_writer.__version__)
