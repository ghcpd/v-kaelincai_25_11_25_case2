from pathlib import Path
import importlib.util
from importlib.machinery import SourceFileLoader

# Reuse the v1 mock server from Project_A_PreChange without name collision
PRE_MOCK_DIR = Path(__file__).resolve().parents[2] / "Project_A_PreChange" / "mocks"
PRE_MOCK_PATH = PRE_MOCK_DIR / "mock_server_v1.py"

spec = importlib.util.spec_from_loader(
	"pre_mock_server_v1", SourceFileLoader("pre_mock_server_v1", str(PRE_MOCK_PATH))
)
pre_mock = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(pre_mock)

app = pre_mock.app
