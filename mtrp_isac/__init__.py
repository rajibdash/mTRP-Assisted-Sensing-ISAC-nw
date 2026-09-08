"""mTRP-Assisted-Sensing-ISAC-nw-.

Multi-TRP assisted UAV detection in 3GPP 5G-Advanced ISAC networks.

The package provides a reproducible system-level simulation of a
multi-TRP (Transmission/Reception Point) Integrated Sensing and
Communication (ISAC) network that detects and localizes a UAV target,
together with the AI/ML-Ops tooling used to train, evaluate, register,
serve, and monitor machine-learning models that assist the sensing
pipeline.

Subpackages
-----------
simulation
    Deterministic, seedable system-level simulation (channel model,
    multi-TRP sensing receiver, UAV environment, TRP agents).
mlops
    Training, evaluation, model registry, experiment tracking,
    inference, and drift monitoring for ML-assisted sensing.
"""

from mtrp_isac.simulation import (
    AgentObservation,
    CentralFusionAgent,
    IsacSystemConfig,
    SensingResult,
    TrpAgent,
    UavEnvironment,
    build_default_config,
    crlb_position,
    detect_presence,
    localise_target,
)
from mtrp_isac.mlops import (
    DriftMonitor,
    ExperimentTracker,
    InferenceService,
    ModelRegistry,
    TrpSelectionNet,
    evaluate_detector,
    evaluate_localiser,
    generate_dataset,
    train,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # simulation
    "AgentObservation",
    "CentralFusionAgent",
    "IsacSystemConfig",
    "SensingResult",
    "TrpAgent",
    "UavEnvironment",
    "build_default_config",
    "crlb_position",
    "detect_presence",
    "localise_target",
    # mlops
    "DriftMonitor",
    "ExperimentTracker",
    "InferenceService",
    "ModelRegistry",
    "TrpSelectionNet",
    "evaluate_detector",
    "evaluate_localiser",
    "generate_dataset",
    "train",
]
