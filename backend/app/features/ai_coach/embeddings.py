from functools import lru_cache
from os import getenv
from pathlib import Path
from threading import Lock


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_model_load_lock = Lock()


@lru_cache(maxsize=1)
def get_embedding_model():
    model_dir = getenv("MINILM_ONNX_MODEL_DIR")
    if model_dir:
        return OnnxEmbeddingModel(Path(model_dir))

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        MODEL_NAME
    )


class OnnxEmbeddingModel:
    def __init__(self, model_dir: Path) -> None:
        import onnxruntime
        from tokenizers import Tokenizer

        self.tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=256)
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        self.session = onnxruntime.InferenceSession(
            str(model_dir / "model.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )

    def encode(self, text: str, *, normalize_embeddings: bool):
        import numpy as np

        tokens = self.tokenizer.encode(text)
        features = {
            "input_ids": [tokens.ids],
            "attention_mask": [tokens.attention_mask],
            "token_type_ids": [tokens.type_ids],
        }
        inputs = {
            item.name: np.asarray(features[item.name], dtype=np.int64)
            for item in self.session.get_inputs()
        }
        hidden_states = self.session.run(["last_hidden_state"], inputs)[0][0]
        weights = np.asarray(tokens.attention_mask, dtype=np.float32)
        embedding = np.average(hidden_states, axis=0, weights=weights)
        if normalize_embeddings:
            embedding /= max(float(np.linalg.norm(embedding)), 1e-12)
        return embedding


def generate_embedding(
    text: str,
) -> list[float]:
    with _model_load_lock:
        model = get_embedding_model()

    embedding = model.encode(
        text,
        normalize_embeddings=True,
    )

    return embedding.tolist()
