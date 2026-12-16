import json
from sa_sparrow import production

def test_production_is_shared_runner_without_certificate_path():
    from sa_sparrow.runner import run
    assert production.run is run
