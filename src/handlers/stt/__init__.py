from .stt import STTHandler
# 已剥离：custom 命令 STT
# from .custom_handler import CustomSRHandler
# from .sphinx_handler import SphinxHandler
# from .witai_handler import WitAIHandler
# from .googlesr_handler import GoogleSRHandler
# from .vosk_handler import VoskHandler
# 已剥离：Whisper STT
# from .whisper_handler import WhisperHandler 
# from .groqsr_handler import GroqSRHandler
# 已剥离：OpenAI Whisper API STT
# from .openaisr_handler import OpenAISRHandler
# from .whispercpp_handler import WhisperCPPHandler
# from .openwakeword_handler import OpenWakeWordHandler
# from .mistral_stt_handler import MistralSTTHandler
from .tinyasr_handler import TinyASRHandler

__all__ = [
    "STTHandler",
    # 已剥离：custom 命令 STT
    # "CustomSRHandler",
    # "SphinxHandler",
    # "WitAIHandler",
    # "GoogleSRHandler",
    # "VoskHandler",
    # 已剥离：Whisper STT
    # "WhisperHandler",
    # "GroqSRHandler",
    # 已剥离：OpenAI Whisper API STT
    # "OpenAISRHandler",
    # "WhisperCPPHandler",
    # "OpenWakeWordHandler",
    # "MistralSTTHandler",
    "TinyASRHandler",
]
