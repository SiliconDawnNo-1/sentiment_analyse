from functools import lru_cache
from typing import List
import numpy as np
from loguru import logger
from sentence_transformers import SentenceTransformer

from engines.contracts.settings import get_settings

class RoutingSentenceEmbedder:

    @lru_cache(maxsize=None)
    def _get_model(self) -> SentenceTransformer:
        settings = get_settings()
        if settings.INSIGHT_SEMANTIC_ROUTING_MODEL:
            model_name = settings.INSIGHT_SEMANTIC_ROUTING_MODEL
        else:
            model_name = settings.INSIGHT_EMBEDDING_MODEL
        logger.info(f"[RoutingSentenceEmbedder] 加载路由模型: {model_name}")
        return SentenceTransformer(str(model_name))

    def encode(self, texts: List[str]) -> np.ndarray:
        model = self._get_model()
        emb = model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True
        )
        return emb

routing_embedder = RoutingSentenceEmbedder()
