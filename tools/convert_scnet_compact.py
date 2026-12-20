"""Convert SCNet to a compact ARM-targeted ORT model without expanding INT8 weights."""
import argparse
from pathlib import Path
import onnxruntime as ort
from onnxruntime.tools.ort_format_model import create_config_from_models


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    parser.add_argument("--other-model", type=Path, action="append", default=[])
    args = parser.parse_args()
    if ort.__version__ != "1.20.1":
        raise RuntimeError("Use onnxruntime==1.20.1 to match the Android native source tag.")
    source = args.source.resolve(strict=True)
    other_models = [p.resolve(strict=True) for p in args.other_model]
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / (source.stem + ".ort")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    options.optimized_model_filepath = str(target)
    options.add_session_config_entry("session.save_model_format", "ORT")
    options.add_session_config_entry("session.qdqisint8allowed", "1")
    session = ort.InferenceSession(
        str(source), options, providers=["CPUExecutionProvider"],
        disabled_optimizers=["NchwcTransformer", "ConstantFolding"],
    )
    del session
    create_config_from_models(
        [target], target.with_suffix(".required_operators.config"), False,
    )
    if other_models:
        create_config_from_models(
            [*other_models, target], output_dir / "required_operators.config", False,
        )
    print(f"Saved {target} ({target.stat().st_size:,} bytes)")
    print("Rebuild the reduced Android AAR with the generated operator configuration.")


if __name__ == "__main__":
    main()
