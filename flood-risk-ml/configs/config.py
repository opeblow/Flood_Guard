from dataclasses import dataclass
from pathlib import Path


@dataclass
class DataConfig:
    raw_data_path = r"C:\Users\user\Documents\flood risk\data\flood_dataset_classification.csv"
    processed_data_path: Path = Path("data/processed")
    test_size: float = 0.2
    random_state: int = 42


@dataclass
class ModelConfig:
    input_size: int = 5
    hidden_sizes: list = None
    output_size: int = 1
    dropout: float = 0.3
    
    def __post_init__(self):
        if self.hidden_sizes is None:
            self.hidden_sizes = [64, 32, 16]


@dataclass
class TrainingConfig:
    epochs: int = 100
    batch_size: int = 32
    learning_rate: float = 0.001
    patience: int = 10
    min_delta: float = 0.001


@dataclass
class LoggingConfig:
    log_dir: Path = Path("logs")
    log_level: str = "INFO"
    rotation: str = "10 MB"
    retention: str = "7 days"
