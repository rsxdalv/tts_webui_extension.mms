"""The MMS registrar must keep its OpenAI server on this machine whichever harness release the
engine venv has (releases before 1.5.1 default to 0.0.0.0 and no key).

    python -m unittest tests.test_openai_api_adapter
"""

import os
import sys
import types
import unittest
from unittest import mock

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)


class RegisterTest(unittest.TestCase):
    def test_the_engine_server_binds_loopback_and_registers_mms(self):
        harness = types.ModuleType("tts_webui_extension.openai_tts_api.harness")
        harness.setup_oai_server = mock.Mock()
        modules = {
            "tts_webui_extension.openai_tts_api": types.ModuleType("tts_webui_extension.openai_tts_api"),
            "tts_webui_extension.openai_tts_api.harness": harness,
        }
        with mock.patch.dict(sys.modules, modules), mock.patch.dict(os.environ, {"OPENAI_PROXY_HOST": "http://127.0.0.1:7778"}):
            from tts_webui_extension.mms import openai_api_adapter

            openai_api_adapter.register()
        kwargs = harness.setup_oai_server.call_args.kwargs
        self.assertEqual(kwargs["host"], "127.0.0.1")
        self.assertEqual(kwargs["model"], "mms")

    def test_nothing_is_started_inside_the_gradio_host_path_without_the_proxy_host(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("OPENAI_PROXY_HOST", None)
            from tts_webui_extension.mms import openai_api_adapter

            with mock.patch.object(openai_api_adapter, "register_unsafe_outprocess") as out, mock.patch.object(
                openai_api_adapter, "register_unsafe_inprocess"
            ) as inproc:
                openai_api_adapter.register()
        out.assert_not_called()
        inproc.assert_called_once()


if __name__ == "__main__":
    unittest.main()
